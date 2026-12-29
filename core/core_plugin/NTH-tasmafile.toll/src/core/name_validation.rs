//! Single name validation for create/rename/duplicate/paste/extract
//! (doc 03, secao 1.4) e nomeacao deterministica de conflitos (doc 03, secao 4.5).

use std::ffi::OsStr;
use std::os::unix::ffi::OsStrExt;
use std::path::Path;

/// Valida um nome de arquivo unico (nao um caminho). Retorna um motivo
/// exibivel ao usuario
/// in pt-BR on failure.
pub fn validate_name(name: &OsStr) -> Result<(), String> {
    let bytes = name.as_bytes();
    if bytes.is_empty() || bytes.iter().all(|b| *b == b' ') {
        return Err("o nome nao pode ficar vazio".to_string());
    }
    if name == "." || name == ".." {
        return Err("nome reservado do sistema de arquivos".to_string());
    }
    if bytes.contains(&b'/') || bytes.contains(&0) {
        return Err("caracteres nao permitidos em nomes de arquivo (/, NUL)".to_string());
    }
    if bytes.len() > 255 {
        return Err("o nome excede o limite de 255 bytes do sistema de arquivos".to_string());
    }
    Ok(())
}

/// Warning (not rejection) for names Windows/SMB dislikes (doc 03 sec. 1.4).
pub fn name_warning(name: &OsStr) -> Option<String> {
    let s = name.to_string_lossy();
    if s.starts_with(' ') || s.ends_with(' ') || s.ends_with('.') {
        Some("este nome comeca ou termina com espaco ou ponto; confirme mesmo assim".to_string())
    } else {
        None
    }
}

/// Extensoes compostas tratadas antes da simples (doc 03, secao 4.5).
const COMPOUND_EXTS: [&str; 10] = [
    ".tar.gz",
    ".tar.bz2",
    ".tar.xz",
    ".tar.zst",
    ".tar.lz4",
    ".tar.lzma",
    ".tar.br",
    ".tar.7z",
    ".tar",
    ".tgz",
];

/// Split `arquivo.tar.gz` into (`arquivo`, `.tar.gz`).
pub fn split_compound_ext(name: &str) -> (&str, &str) {
    let lower = name.to_lowercase();
    for ext in COMPOUND_EXTS {
        if lower.ends_with(ext) && name.len() > ext.len() {
            return (
                &name[..name.len() - ext.len()],
                &name[name.len() - ext.len()..],
            );
        }
    }
    match name.rfind('.') {
        Some(0) | None => (name, ""),
        Some(i) => (&name[..i], &name[i..]),
    }
}

/// Next free name in `dir` following the `(2)`, `(3)` scheme:
/// `arquivo.txt` -> `arquivo (2).txt`, `backup.tar.gz` -> `backup (2).tar.gz`.
/// Probes real existence; callers creating exclusively (create_new/create_dir)
/// still treat the syscall as authoritative (doc 03 sec. 1.5).
pub fn unique_name_in(dir: &Path, desired: &str) -> String {
    if !dir.join(desired).exists() {
        // symlink_metadata so dangling links also count as taken
        if std::fs::symlink_metadata(dir.join(desired)).is_err() {
            return desired.to_string();
        }
    }
    let (stem, ext) = split_compound_ext(desired);
    let mut n = 2u32;
    loop {
        let candidate = format!("{stem} ({n}){ext}");
        if std::fs::symlink_metadata(dir.join(&candidate)).is_err() {
            return candidate;
        }
        n += 1;
    }
}
