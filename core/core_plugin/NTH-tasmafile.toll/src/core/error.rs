//! Erro tipado da aplicacao (docs 01, secao 9, e 05, secao 8).
//!
//! Toda variante carrega o caminho afetado e a operacao. Errnos brutos
//! sao mapeados para variantes nomeadas para a UI mostrar uma mensagem
//! acionavel em vez de `operacao falhou`.

use std::io;
use std::path::PathBuf;

use thiserror::Error;

/// O que o core estava fazendo quando a falha aconteceu.
pub type Op = &'static str;

#[derive(Debug, Error)]
pub enum AppError {
    #[error("sem permissao ({op}) em {path}: {source}")]
    PermissionDenied {
        path: PathBuf,
        op: Op,
        source: io::Error,
    },

    #[error("nao encontrado ({op}): {path}")]
    NotFound { path: PathBuf, op: Op },

    #[error("ja existe: {path}")]
    AlreadyExists { path: PathBuf },

    #[error("dispositivo diferente ao mover {from} para {to} (EXDEV)")]
    CrossDevice { from: PathBuf, to: PathBuf },

    #[error("disco cheio ({op}) em {path}: restam menos espaco que o necessario")]
    DiskFull { path: PathBuf, op: Op },

    #[error("volume somente leitura ({op}): {path}")]
    ReadOnlyFs { path: PathBuf, op: Op },

    #[error("nome muito longo ({op}): {path} excede o limite do sistema de arquivos")]
    NameTooLong { path: PathBuf, op: Op },

    #[error("link em ciclo ao resolver destino de {path} ({op})")]
    SymlinkLoop { path: PathBuf, op: Op },

    #[error("componente nao e diretorio ({op}): {path}")]
    NotDir { path: PathBuf, op: Op },

    #[error("erro de dispositivo ({op}) em {path}: {source}")]
    Io {
        path: PathBuf,
        op: Op,
        source: io::Error,
    },

    #[error("nome invalido: {reason}")]
    InvalidName { reason: String },

    #[error("operacao cancelada pelo usuario")]
    Cancelled,

    #[error("arquivo compactado: {0}")]
    Archive(String),

    #[error("{op} falhou em {path}: {source}")]
    Other {
        path: PathBuf,
        op: Op,
        source: io::Error,
    },
}

impl AppError {
    /// Mapeia um `io::Error` (com seu errno bruto quando disponivel) para uma variante nomeada.
    pub fn from_io(path: &std::path::Path, op: Op, source: io::Error) -> Self {
        let path = path.to_path_buf();
        match source.raw_os_error() {
            Some(libc::EACCES) | Some(libc::EPERM) => {
                return AppError::PermissionDenied { path, op, source };
            }
            Some(libc::ENOENT) => return AppError::NotFound { path, op },
            Some(libc::EEXIST) => return AppError::AlreadyExists { path },
            Some(libc::EXDEV) => {
                return AppError::CrossDevice {
                    from: path.clone(),
                    to: path,
                };
            }
            Some(libc::ENOSPC) | Some(libc::EDQUOT) => {
                return AppError::DiskFull { path, op };
            }
            Some(libc::EROFS) => return AppError::ReadOnlyFs { path, op },
            Some(libc::ENAMETOOLONG) => return AppError::NameTooLong { path, op },
            Some(libc::ELOOP) => return AppError::SymlinkLoop { path, op },
            Some(libc::ENOTDIR) => return AppError::NotDir { path, op },
            Some(libc::EIO) => return AppError::Io { path, op, source },
            _ => {}
        }
        match source.kind() {
            io::ErrorKind::PermissionDenied => AppError::PermissionDenied { path, op, source },
            io::ErrorKind::NotFound => AppError::NotFound { path, op },
            io::ErrorKind::AlreadyExists => AppError::AlreadyExists { path },
            io::ErrorKind::StorageFull => AppError::DiskFull { path, op },
            io::ErrorKind::ReadOnlyFilesystem => AppError::ReadOnlyFs { path, op },
            io::ErrorKind::CrossesDevices => AppError::CrossDevice {
                from: path.clone(),
                to: path,
            },
            _ => AppError::Other { path, op, source },
        }
    }
}

pub type AppResult<T> = Result<T, AppError>;
