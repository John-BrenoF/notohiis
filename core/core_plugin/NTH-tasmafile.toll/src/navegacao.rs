use std::path::{Path, PathBuf};

use crate::core::entry::FileEntry;
use crate::core::scanner;

pub fn home() -> PathBuf {
    std::env::var_os("HOME")
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("/"))
}

pub fn listar_diretorios(dir: &Path) -> Vec<FileEntry> {
    let mut entradas: Vec<FileEntry> = scanner::scan_dir_sync(dir)
        .unwrap_or_default()
        .into_iter()
        .filter(|entrada| entrada.path.is_dir())
        .collect();
    entradas.sort_by(|a, b| {
        a.display_name()
            .to_lowercase()
            .cmp(&b.display_name().to_lowercase())
    });
    entradas
}

pub struct Lugar {
    pub rotulo: String,
    pub icone: &'static str,
    pub caminho: PathBuf,
}

pub fn lugares() -> Vec<Lugar> {
    let mut itens = vec![Lugar {
        rotulo: "Pasta pessoal".to_string(),
        icone: "home.svg",
        caminho: home(),
    }];

    for (rotulo, icone, caminho) in [
        ("Área de trabalho", "folder-desktop.svg", dirs::desktop_dir()),
        ("Documentos", "folder-documentos.svg", dirs::document_dir()),
        ("Downloads", "folder-downloads.svg", dirs::download_dir()),
        ("Imagens", "folder-imagens.svg", dirs::picture_dir()),
        ("Músicas", "folder-musicas.svg", dirs::audio_dir()),
        ("Vídeos", "folder-videos.svg", dirs::video_dir()),
    ] {
        if let Some(caminho) = caminho {
            if caminho.is_dir() {
                itens.push(Lugar {
                    rotulo: rotulo.to_string(),
                    icone,
                    caminho,
                });
            }
        }
    }

    let projetos = home().join("Projetos");
    if projetos.is_dir() {
        itens.push(Lugar {
            rotulo: "Projetos".to_string(),
            icone: "folder.svg",
            caminho: projetos,
        });
    }

    itens
}
