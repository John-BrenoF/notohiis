use std::path::{Path, PathBuf};

use crate::core::{error::AppError, name_validation};

pub struct Editor {
    pub texto: String,
    pub cursor: usize,
    pub erro: Option<String>,
}

impl Editor {
    pub fn nova(dir: &Path) -> Self {
        let texto = name_validation::unique_name_in(dir, "Nova pasta");
        let cursor = texto.len();
        Self {
            texto,
            cursor,
            erro: None,
        }
    }

    pub fn inserir(&mut self, c: char) {
        self.texto.insert(self.cursor, c);
        self.cursor += c.len_utf8();
        self.erro = None;
    }

    pub fn apagar(&mut self) {
        if self.cursor == 0 {
            return;
        }
        if let Some((indice, _)) = self.texto[..self.cursor].char_indices().last() {
            self.texto.remove(indice);
            self.cursor = indice;
        }
        self.erro = None;
    }

    pub fn esquerda(&mut self) {
        if let Some((indice, _)) = self.texto[..self.cursor].char_indices().last() {
            self.cursor = indice;
        }
    }

    pub fn direita(&mut self) {
        if self.cursor < self.texto.len() {
            let proximo = self.texto[self.cursor..]
                .chars()
                .next()
                .map(char::len_utf8)
                .unwrap_or(0);
            self.cursor += proximo;
        }
    }

    pub fn criar(&mut self, dir: &Path) -> Result<PathBuf, String> {
        let texto = self.texto.trim().to_string();
        if texto.starts_with('/') || texto.split('/').any(|parte| parte == "..") {
            return Err("caminho deve ser relativo a pasta atual".to_string());
        }
        for parte in texto.split('/') {
            name_validation::validate_name(std::ffi::OsStr::new(parte))?;
        }
        let destino = dir.join(&texto);
        std::fs::create_dir_all(&destino)
            .map(|_| destino.clone())
            .map_err(|e| AppError::from_io(&destino, "criar pasta", e).to_string())
    }
}
