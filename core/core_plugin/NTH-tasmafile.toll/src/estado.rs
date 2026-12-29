use std::path::PathBuf;
use std::sync::{Arc, Mutex};

use gpui::{Context, FocusHandle, KeyDownEvent};

use crate::core::entry::FileEntry;
use crate::editor::Editor;
use crate::navegacao;

pub enum Saida {
    Selecionado(PathBuf),
    Cancelado,
}

pub struct Seletor {
    pub focus_handle: FocusHandle,
    pub dir: PathBuf,
    pub entradas: Vec<FileEntry>,
    pub selecionado: usize,
    pub editor: Option<Editor>,
    pub saida: Arc<Mutex<Option<Saida>>>,
    pub historico_voltar: Vec<PathBuf>,
    pub historico_avancar: Vec<PathBuf>,
}

impl Seletor {
    pub fn novo(cx: &mut Context<Self>, saida: Arc<Mutex<Option<Saida>>>) -> Self {
        let dir = navegacao::home();
        let entradas = navegacao::listar_diretorios(&dir);
        Self {
            focus_handle: cx.focus_handle(),
            dir,
            entradas,
            selecionado: 0,
            editor: None,
            saida,
            historico_voltar: Vec::new(),
            historico_avancar: Vec::new(),
        }
    }

    pub fn atualizar(&mut self) {
        self.entradas = navegacao::listar_diretorios(&self.dir);
        if self.selecionado >= self.entradas.len() {
            self.selecionado = self.entradas.len().saturating_sub(1);
        }
    }

    pub fn entrar(&mut self, caminho: PathBuf) {
        if caminho == self.dir {
            return;
        }
        self.historico_voltar.push(self.dir.clone());
        self.historico_avancar.clear();
        self.ir_para(caminho);
    }

    fn ir_para(&mut self, caminho: PathBuf) {
        self.dir = caminho;
        self.selecionado = 0;
        self.atualizar();
    }

    pub fn subir(&mut self) {
        if let Some(pai) = self.dir.parent() {
            let destino = pai.to_path_buf();
            self.entrar(destino);
        }
    }

    pub fn can_back(&self) -> bool {
        !self.historico_voltar.is_empty()
    }

    pub fn can_forward(&self) -> bool {
        !self.historico_avancar.is_empty()
    }

    pub fn go_back(&mut self) {
        if let Some(destino) = self.historico_voltar.pop() {
            self.historico_avancar.push(self.dir.clone());
            self.ir_para(destino);
        }
    }

    pub fn go_forward(&mut self) {
        if let Some(destino) = self.historico_avancar.pop() {
            self.historico_voltar.push(self.dir.clone());
            self.ir_para(destino);
        }
    }

    pub fn confirmar_pasta(&mut self, cx: &mut Context<Self>) {
        let destino = self.dir.clone();
        self.finalizar(Saida::Selecionado(destino), cx);
    }

    pub fn cancelar(&mut self, cx: &mut Context<Self>) {
        self.finalizar(Saida::Cancelado, cx);
    }

    fn finalizar(&mut self, saida: Saida, cx: &mut Context<Self>) {
        if let Ok(mut destino) = self.saida.lock() {
            *destino = Some(saida);
        }
        cx.quit();
    }

    pub fn confirmar_nova_pasta(&mut self, cx: &mut Context<Self>) {
        let dir = self.dir.clone();
        if let Some(mut ed) = self.editor.take() {
            match ed.criar(&dir) {
                Ok(novo) => self.entrar(novo),
                Err(mensagem) => {
                    ed.erro = Some(mensagem);
                    self.editor = Some(ed);
                }
            }
        }
        cx.notify();
    }

    pub fn fechar_editor(&mut self, cx: &mut Context<Self>) {
        self.editor = None;
        cx.notify();
    }

    fn mover(&mut self, delta: i64, cx: &mut Context<Self>) {
        if self.entradas.is_empty() {
            return;
        }
        let maximo = self.entradas.len() as i64 - 1;
        let proximo = (self.selecionado as i64 + delta).clamp(0, maximo);
        self.selecionado = proximo as usize;
        cx.notify();
    }

    fn abrir_selecionado(&mut self, cx: &mut Context<Self>) {
        if let Some(entrada) = self.entradas.get(self.selecionado) {
            let destino = entrada.path.clone();
            self.entrar(destino);
            cx.notify();
        }
    }

    pub fn tecla(&mut self, ev: &KeyDownEvent, cx: &mut Context<Self>) {
        let ks = &ev.keystroke;
        let key_owned;
        let key: &str = if ks.key.len() == 1 {
            key_owned = ks.key.to_lowercase();
            &key_owned
        } else {
            &ks.key
        };
        let ctrl = ks.modifiers.control;
        let alt = ks.modifiers.alt;

        if let Some(editor) = &mut self.editor {
            match key {
                "escape" => self.editor = None,
                "enter" => {
                    self.confirmar_nova_pasta(cx);
                    return;
                }
                "backspace" => editor.apagar(),
                "left" => editor.esquerda(),
                "right" => editor.direita(),
                "home" => editor.cursor = 0,
                "end" => editor.cursor = editor.texto.len(),
                _ => {
                    if !ctrl && !alt {
                        for c in ks.key.chars() {
                            if !c.is_control() {
                                editor.inserir(c);
                            }
                        }
                    }
                }
            }
            cx.notify();
            return;
        }

        match key {
            "escape" => self.cancelar(cx),
            "up" => self.mover(-1, cx),
            "down" => self.mover(1, cx),
            "enter" if ctrl => self.confirmar_pasta(cx),
            "enter" => self.abrir_selecionado(cx),
            "backspace" => {
                self.subir();
                cx.notify();
            }
            "left" if alt => {
                self.go_back();
                cx.notify();
            }
            "right" if alt => {
                self.go_forward();
                cx.notify();
            }
            "home" => {
                let destino = navegacao::home();
                self.entrar(destino);
                cx.notify();
            }
            "n" => {
                self.editor = Some(Editor::nova(&self.dir));
                cx.notify();
            }
            _ => {}
        }
    }
}
