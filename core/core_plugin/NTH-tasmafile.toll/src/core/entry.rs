//! Central data model (doc 01, section 3).
//!
//! `FileEntry` is deliberately dumb: plain data, no I/O methods. Names are
//! `OsString`/`PathBuf` and never forced to `String` — Linux filenames are
//! arbitrary byte sequences except `/` and NUL.

use std::ffi::OsString;
use std::fs::FileType;
use std::os::unix::ffi::{OsStrExt, OsStringExt};
use std::os::unix::fs::{FileTypeExt, MetadataExt};
use std::path::{Path, PathBuf};
use std::time::SystemTime;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum EntryKind {
    File,
    Directory,
    Symlink,
    Fifo,
    Socket,
    BlockDevice,
    CharDevice,
    Other,
}

impl EntryKind {
    pub fn from_file_type(ft: FileType) -> Self {
        if ft.is_dir() {
            EntryKind::Directory
        } else if ft.is_file() {
            EntryKind::File
        } else if ft.is_symlink() {
            EntryKind::Symlink
        } else if ft.is_fifo() {
            EntryKind::Fifo
        } else if ft.is_socket() {
            EntryKind::Socket
        } else if ft.is_block_device() {
            EntryKind::BlockDevice
        } else if ft.is_char_device() {
            EntryKind::CharDevice
        } else {
            EntryKind::Other
        }
    }

    pub fn from_mode(mode: u32) -> Self {
        match mode & libc::S_IFMT {
            libc::S_IFREG => EntryKind::File,
            libc::S_IFDIR => EntryKind::Directory,
            libc::S_IFLNK => EntryKind::Symlink,
            libc::S_IFIFO => EntryKind::Fifo,
            libc::S_IFSOCK => EntryKind::Socket,
            libc::S_IFBLK => EntryKind::BlockDevice,
            libc::S_IFCHR => EntryKind::CharDevice,
            _ => EntryKind::Other,
        }
    }

    pub fn is_dir_like(self) -> bool {
        matches!(self, EntryKind::Directory)
    }

    /// Rotulo de tipo legivel (pt-BR, combinando com a linguagem das mensagens do doc 05).
    pub fn label(self) -> &'static str {
        match self {
            EntryKind::File => "arquivo",
            EntryKind::Directory => "pasta",
            EntryKind::Symlink => "link simbolico",
            EntryKind::Fifo => "pipe (FIFO)",
            EntryKind::Socket => "socket",
            EntryKind::BlockDevice => "dispositivo de bloco",
            EntryKind::CharDevice => "dispositivo de caractere",
            EntryKind::Other => "item especial",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct FileMeta {
    pub len: u64,
    pub modified: SystemTime,
    pub accessed: SystemTime,
    pub created: Option<SystemTime>,
    pub mode: u32,
    pub uid: u32,
    pub gid: u32,
    pub dev: u64,
    pub ino: u64,
    pub nlink: u64,
}

impl FileMeta {
    pub fn from_metadata(md: &std::fs::Metadata) -> Self {
        Self {
            len: md.len(),
            modified: md.modified().unwrap_or(SystemTime::UNIX_EPOCH),
            accessed: md.accessed().unwrap_or(SystemTime::UNIX_EPOCH),
            created: md.created().ok(),
            mode: md.mode(),
            uid: md.uid(),
            gid: md.gid(),
            dev: md.dev(),
            ino: md.ino(),
            nlink: md.nlink(),
        }
    }
}

/// Paleta fechada de cores de pasta (doc 04, secao 1.4). A forma em string
/// e estavel no armazenamento em disco para um futuro `Custom(hex)` migrar.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum FolderColorId {
    Blue,
    Teal,
    Green,
    Yellow,
    Orange,
    Red,
    Purple,
    Pink,
    Gray,
}

impl FolderColorId {
    pub const ALL: [FolderColorId; 9] = [
        FolderColorId::Blue,
        FolderColorId::Teal,
        FolderColorId::Green,
        FolderColorId::Yellow,
        FolderColorId::Orange,
        FolderColorId::Red,
        FolderColorId::Purple,
        FolderColorId::Pink,
        FolderColorId::Gray,
    ];

    pub fn as_str(self) -> &'static str {
        match self {
            FolderColorId::Blue => "blue",
            FolderColorId::Teal => "teal",
            FolderColorId::Green => "green",
            FolderColorId::Yellow => "yellow",
            FolderColorId::Orange => "orange",
            FolderColorId::Red => "red",
            FolderColorId::Purple => "purple",
            FolderColorId::Pink => "pink",
            FolderColorId::Gray => "gray",
        }
    }

    #[allow(clippy::should_implement_trait)]
    pub fn from_str(s: &str) -> Option<Self> {
        Self::ALL.iter().copied().find(|c| c.as_str() == s)
    }

    /// Hex de referencia para o corpo da pasta.
    pub fn hex(self) -> &'static str {
        match self {
            FolderColorId::Blue => "#4A90D9",
            FolderColorId::Teal => "#3FA7A0",
            FolderColorId::Green => "#6DBE5A",
            FolderColorId::Yellow => "#E8C84A",
            FolderColorId::Orange => "#E8913A",
            FolderColorId::Red => "#D95A4E",
            FolderColorId::Purple => "#9A6BC9",
            FolderColorId::Pink => "#D96CA8",
            FolderColorId::Gray => "#9AA0A6",
        }
    }

    /// Tom mais escuro para a aba traseira do icone da pasta.
    pub fn tab_hex(self) -> &'static str {
        match self {
            FolderColorId::Blue => "#3B74B0",
            FolderColorId::Teal => "#31847E",
            FolderColorId::Green => "#559C46",
            FolderColorId::Yellow => "#C9A93B",
            FolderColorId::Orange => "#C6732B",
            FolderColorId::Red => "#B6473E",
            FolderColorId::Purple => "#7D55A6",
            FolderColorId::Pink => "#B5578A",
            FolderColorId::Gray => "#7C8288",
        }
    }

    pub fn label_pt(self) -> &'static str {
        match self {
            FolderColorId::Blue => "azul",
            FolderColorId::Teal => "verde-azulado",
            FolderColorId::Green => "verde",
            FolderColorId::Yellow => "amarelo",
            FolderColorId::Orange => "laranja",
            FolderColorId::Red => "vermelho",
            FolderColorId::Purple => "roxo",
            FolderColorId::Pink => "rosa",
            FolderColorId::Gray => "cinza",
        }
    }
}

#[derive(Debug, Clone)]
pub struct FileEntry {
    pub path: PathBuf,
    pub name: OsString,
    pub kind: EntryKind,
    pub is_symlink: bool,
    /// `Some(true)` quando o destino do symlink nao resolve (doc 05, secao 4).
    pub symlink_broken: Option<bool>,
    /// Symlink apenas: se o destino resolvido e diretorio.
    pub symlink_target_is_dir: Option<bool>,
    pub metadata: Option<FileMeta>,
    /// Resolvido sob demanda, nunca durante a varredura barata (doc 01, secao 3).
    pub mime: Option<String>,
    pub color: Option<FolderColorId>,
    pub tags: Vec<u64>,
    /// Trash-view enrichment (doc 03 sec. 5.2).
    pub trash_original: Option<PathBuf>,
    pub trash_deleted: Option<String>,
}

impl FileEntry {
    /// Construcao barata a partir de uma entrada de diretorio: nome + tipo apenas, sem stat.
    pub fn cheap(path: PathBuf, name: OsString, ft: FileType) -> Self {
        let kind = EntryKind::from_file_type(ft);
        Self {
            path,
            name,
            kind,
            is_symlink: kind == EntryKind::Symlink,
            symlink_broken: None,
            symlink_target_is_dir: None,
            metadata: None,
            mime: None,
            color: None,
            tags: Vec::new(),
            trash_original: None,
            trash_deleted: None,
        }
    }

    pub fn new(path: PathBuf) -> Self {
        let name = path
            .components()
            .next_back()
            .map(|c| c.as_os_str().to_os_string())
            .unwrap_or_default();
        Self {
            path,
            name,
            kind: EntryKind::Other,
            is_symlink: false,
            symlink_broken: None,
            symlink_target_is_dir: None,
            metadata: None,
            mime: None,
            color: None,
            tags: Vec::new(),
            trash_original: None,
            trash_deleted: None,
        }
    }

    /// Fill `metadata` via `symlink_metadata` (lstat, never follows the link
    /// itself) and resolve `symlink_broken` for links. Missing metadata is
    /// not an error: `metadata` stays `None` (doc 01 sec. 3).
    pub fn load_metadata(&mut self) {
        if let Ok(md) = std::fs::symlink_metadata(&self.path) {
            self.kind = EntryKind::from_mode(md.mode());
            self.is_symlink = self.kind == EntryKind::Symlink;
            self.metadata = Some(FileMeta::from_metadata(&md));
        }
        if self.is_symlink {
            self.symlink_target_is_dir = std::fs::metadata(&self.path).map(|m| m.is_dir()).ok();
            self.symlink_broken = Some(match std::fs::metadata(&self.path) {
                Ok(_) => false,
                Err(e) => {
                    e.raw_os_error() == Some(libc::ENOENT)
                        || e.raw_os_error() == Some(libc::ELOOP)
                        || e.kind() == std::io::ErrorKind::NotFound
                }
            });
        }
    }

    pub fn is_hidden(&self) -> bool {
        self.name.as_bytes().first() == Some(&b'.')
    }

    pub fn is_dir(&self) -> bool {
        self.kind == EntryKind::Directory
    }

    /// Nome de exibicao: a conversao lossy acontece so aqui, na pintura.
    /// Newline/tab are escaped so hostile names cannot break layout.
    pub fn display_name(&self) -> String {
        let s = self.name.to_string_lossy();
        s.replace('\n', "␊").replace('\t', "␉").replace('\r', "␍")
    }

    /// Bytes brutos do nome (Unix), para ordenacao e comparacoes seguras com nao-UTF8.
    pub fn name_bytes(&self) -> &[u8] {
        self.name.as_bytes()
    }
}

/// Stable text key for a path in the organization store: UTF-8 when valid,
/// `hex:`-prefixed byte encoding otherwise (doc 05 sec. 5.2).
pub fn path_key(path: &Path) -> String {
    match path.to_str() {
        Some(s) => s.to_string(),
        None => {
            let bytes = path.as_os_str().as_bytes();
            let mut out = String::with_capacity(4 + bytes.len() * 2);
            out.push_str("hex:");
            for b in bytes {
                out.push_str(&format!("{b:02x}"));
            }
            out
        }
    }
}

pub fn key_to_path(key: &str) -> PathBuf {
    if let Some(hex) = key.strip_prefix("hex:") {
        let mut bytes = Vec::with_capacity(hex.len() / 2);
        let hb = hex.as_bytes();
        let mut i = 0;
        while i + 1 < hb.len() {
            let hi = (hb[i] as char).to_digit(16).unwrap_or(0) as u8;
            let lo = (hb[i + 1] as char).to_digit(16).unwrap_or(0) as u8;
            bytes.push((hi << 4) | lo);
            i += 2;
        }
        PathBuf::from(OsString::from_vec(bytes))
    } else {
        PathBuf::from(key)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn non_utf8_path_key_roundtrips() {
        use std::os::unix::ffi::OsStringExt;
        let p = PathBuf::from(OsString::from_vec(vec![b'/', 0xFF, b'a']));
        assert_eq!(key_to_path(&path_key(&p)), p);
        let u = PathBuf::from("/home/john/Documentos");
        assert_eq!(key_to_path(&path_key(&u)), u);
    }

    #[test]
    fn color_str_roundtrips() {
        for c in FolderColorId::ALL {
            assert_eq!(FolderColorId::from_str(c.as_str()), Some(c));
        }
    }
}
