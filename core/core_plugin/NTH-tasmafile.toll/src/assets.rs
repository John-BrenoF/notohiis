use std::borrow::Cow;
use std::collections::HashMap;

use gpui::{AssetSource, SharedString};

#[derive(Default, Clone)]
pub struct EmbeddedAssets {
    map: std::sync::Arc<std::sync::RwLock<HashMap<String, Vec<u8>>>>,
}

impl EmbeddedAssets {
    pub fn build() -> Self {
        let mut map: HashMap<String, Vec<u8>> = HashMap::new();
        for (nome, bytes) in [
            ("folder.svg", include_bytes!("../assets/folder.svg").as_slice()),
            (
                "chevron-up.svg",
                include_bytes!("../assets/chevron-up.svg").as_slice(),
            ),
            (
                "chevron-left.svg",
                include_bytes!("../assets/chevron-left.svg").as_slice(),
            ),
            (
                "chevron-right.svg",
                include_bytes!("../assets/chevron-right.svg").as_slice(),
            ),
            ("home.svg", include_bytes!("../assets/home.svg").as_slice()),
            ("plus.svg", include_bytes!("../assets/plus.svg").as_slice()),
            (
                "folder-desktop.svg",
                include_bytes!("../assets/folder-desktop.svg").as_slice(),
            ),
            (
                "folder-documentos.svg",
                include_bytes!("../assets/folder-documentos.svg").as_slice(),
            ),
            (
                "folder-downloads.svg",
                include_bytes!("../assets/folder-downloads.svg").as_slice(),
            ),
            (
                "folder-imagens.svg",
                include_bytes!("../assets/folder-imagens.svg").as_slice(),
            ),
            (
                "folder-musicas.svg",
                include_bytes!("../assets/folder-musicas.svg").as_slice(),
            ),
            (
                "folder-videos.svg",
                include_bytes!("../assets/folder-videos.svg").as_slice(),
            ),
        ] {
            map.insert(nome.to_string(), bytes.to_vec());
        }
        Self {
            map: std::sync::Arc::new(std::sync::RwLock::new(map)),
        }
    }
}

impl AssetSource for EmbeddedAssets {
    fn load(&self, path: &str) -> gpui::Result<Option<Cow<'static, [u8]>>> {
        Ok(self
            .map
            .read()
            .ok()
            .and_then(|m| m.get(path).cloned())
            .map(Cow::Owned))
    }

    fn list(&self, path: &str) -> gpui::Result<Vec<SharedString>> {
        Ok(self
            .map
            .read()
            .map(|m| {
                m.keys()
                    .filter(|k| k.starts_with(path))
                    .map(|k| SharedString::from(k.as_str()))
                    .collect()
            })
            .unwrap_or_default())
    }
}
