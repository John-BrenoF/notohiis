mod assets;
mod core;
mod editor;
mod estado;
mod navegacao;
mod tema;
mod ui;

use std::path::PathBuf;
use std::sync::{Arc, Mutex};

use gpui::prelude::*;
use gpui::{px, size, App, AppContext, Bounds, WindowBounds, WindowOptions};
use gpui_platform::application;

use estado::{Saida, Seletor};

fn main() {
    let args: Vec<String> = std::env::args().collect();

    if args.iter().any(|a| a == "--ls") {
        let indice = args.iter().position(|a| a == "--ls").unwrap();
        let dir = args
            .get(indice + 1)
            .map(PathBuf::from)
            .unwrap_or_else(navegacao::home);
        for entrada in navegacao::listar_diretorios(&dir) {
            println!("{}", entrada.path.display());
        }
        return;
    }

    if args.iter().any(|a| a == "--criar-pasta") {
        let indice = args.iter().position(|a| a == "--criar-pasta").unwrap();
        let dir = args
            .get(indice + 1)
            .map(PathBuf::from)
            .unwrap_or_else(navegacao::home);
        let nome = args.get(indice + 2).cloned().unwrap_or_default();
        let mut ed = editor::Editor {
            texto: nome.clone(),
            cursor: nome.len(),
            erro: None,
        };
        match ed.criar(&dir) {
            Ok(caminho) => println!("{}", caminho.display()),
            Err(mensagem) => {
                eprintln!("{mensagem}");
                std::process::exit(1);
            }
        }
        return;
    }

    let inicial: Option<PathBuf> = args
        .iter()
        .skip(1)
        .find(|a| !a.starts_with('-'))
        .map(PathBuf::from)
        .filter(|p| p.is_dir());

    let saida: Arc<Mutex<Option<Saida>>> = Arc::new(Mutex::new(None));
    let saida_janela = saida.clone();
    let assets = assets::EmbeddedAssets::build();

    application().with_assets(assets).run(move |cx: &mut App| {
        let bounds = Bounds::centered(None, size(px(800.0), px(500.0)), cx);
        let titlebar = gpui::TitlebarOptions {
            title: Some("Abrir projeto — tasmafile".into()),
            ..Default::default()
        };
        let saida_view = saida_janela.clone();
        let inicial_view = inicial.clone();
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                titlebar: Some(titlebar),
                ..Default::default()
            },
            move |window, cx| {
                let view = cx.new(move |cx| {
                    let mut seletor = Seletor::novo(cx, saida_view.clone());
                    if let Some(dir) = &inicial_view {
                        seletor.entrar(dir.clone());
                    }
                    seletor
                });
                window.focus(&view.read(cx).focus_handle.clone(), cx);
                view
            },
        )
        .detach_and_log_err(cx);
        cx.activate(true);
    });

    let resultado = saida.lock().unwrap().take();
    match resultado {
        Some(Saida::Selecionado(caminho)) => println!("{}", caminho.display()),
        _ => std::process::exit(2),
    }
}
