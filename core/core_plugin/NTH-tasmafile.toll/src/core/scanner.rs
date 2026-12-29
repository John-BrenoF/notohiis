//! Varredor de diretorio (doc 01, secoes 2 e 4).
//!
//! Roda numa thread trabalhadora. Emite `FileEntry` baratos (nome + tipo de
//! `DirEntry::file_type()`, no per-entry stat) in bounded batches over a
//! bounded channel, with exactly one terminal event. The cancellation token
//! is checked between batches; the generation lets the view discard stale
//! results after a navigation change.

use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::SyncSender;
use std::time::{Duration, Instant};

use crate::core::entry::FileEntry;
use crate::core::error::{AppError, AppResult};

pub const SCAN_BATCH: usize = 512;

#[derive(Debug)]
pub enum ScanEvent {
    Started {
        generation: u64,
        path: PathBuf,
    },
    Batch {
        generation: u64,
        entries: Vec<FileEntry>,
    },
    Finished {
        generation: u64,
        total: usize,
        elapsed: Duration,
    },
    Failed {
        generation: u64,
        error: AppError,
    },
}

impl ScanEvent {
    pub fn generation(&self) -> u64 {
        match self {
            ScanEvent::Started { generation, .. }
            | ScanEvent::Batch { generation, .. }
            | ScanEvent::Finished { generation, .. }
            | ScanEvent::Failed { generation, .. } => *generation,
        }
    }
}

/// Scan `path`, sending events to `tx`. Blocking: call on a worker thread.
pub fn scan_dir(path: &Path, generation: u64, cancelled: &AtomicBool, tx: &SyncSender<ScanEvent>) {
    let start = Instant::now();
    let _ = tx.send(ScanEvent::Started {
        generation,
        path: path.to_path_buf(),
    });

    let read_dir = match std::fs::read_dir(path) {
        Ok(rd) => rd,
        Err(e) => {
            let _ = tx.send(ScanEvent::Failed {
                generation,
                error: AppError::from_io(path, "ler pasta", e),
            });
            return;
        }
    };

    let mut batch: Vec<FileEntry> = Vec::with_capacity(SCAN_BATCH);
    let mut total: usize = 0;

    for entry in read_dir {
        if cancelled.load(Ordering::Relaxed) {
            return;
        }
        let entry = match entry {
            Ok(e) => e,
            Err(_) => continue,
        };
        let name = entry.file_name();
        let entry_path = entry.path();
        let ft = match entry.file_type() {
            Ok(ft) => ft,
            Err(_) => continue,
        };
        batch.push(FileEntry::cheap(entry_path, name, ft));
        total += 1;

        if batch.len() >= SCAN_BATCH {
            let done = tx.send(ScanEvent::Batch {
                generation,
                entries: std::mem::replace(&mut batch, Vec::with_capacity(SCAN_BATCH)),
            });
            if done.is_err() {
                return;
            }
        }
    }

    if !batch.is_empty() {
        let _ = tx.send(ScanEvent::Batch {
            generation,
            entries: batch,
        });
    }
    let _ = tx.send(ScanEvent::Finished {
        generation,
        total,
        elapsed: start.elapsed(),
    });
}

/// Convenience synchronous scan (tests, headless CLI): collects all batches.
pub fn scan_dir_sync(path: &Path) -> AppResult<Vec<FileEntry>> {
    let (tx, rx) = std::sync::mpsc::sync_channel(SCAN_BATCH * 2);
    let cancelled = AtomicBool::new(false);
    let handle = std::thread::spawn({
        let tx = tx.clone();
        let path = path.to_path_buf();
        move || scan_dir(&path, 1, &cancelled, &tx)
    });
    drop(tx);
    let mut out = Vec::new();
    let mut failure = None;
    for ev in rx {
        match ev {
            ScanEvent::Batch { entries, .. } => out.extend(entries),
            ScanEvent::Failed { error, .. } => failure = Some(error),
            _ => {}
        }
    }
    let _ = handle.join();
    match failure {
        Some(e) => Err(e),
        None => Ok(out),
    }
}
