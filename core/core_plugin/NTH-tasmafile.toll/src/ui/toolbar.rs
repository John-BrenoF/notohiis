use std::path::{Path, PathBuf};

use gpui::prelude::*;
use gpui::{div, px, svg, Context, MouseButton, SharedString};

use crate::editor::Editor;
use crate::estado::Seletor;
use crate::tema::*;

fn nav_button(
    icone: &'static str,
    enabled: bool,
    cx: &mut Context<Seletor>,
    acao: fn(&mut Seletor, &mut Context<Seletor>),
) -> gpui::Stateful<gpui::Div> {
    let cor = if enabled {
        text_primary()
    } else {
        text_disabled()
    };
    div()
        .id(SharedString::from(format!("nav-{icone}-{enabled}")))
        .w(px(30.0))
        .h(px(30.0))
        .flex()
        .items_center()
        .justify_center()
        .rounded_md()
        .when(enabled, |s| s.hover(|s| s.bg(bg_hover())).cursor_pointer())
        .on_mouse_down(
            MouseButton::Left,
            cx.listener(move |this, _ev, _, cx| {
                if enabled {
                    acao(this, cx);
                }
            }),
        )
        .child(svg().path(icone).size(px(18.0)).text_color(cor))
}

fn ir_voltar(this: &mut Seletor, cx: &mut Context<Seletor>) {
    this.go_back();
    cx.notify();
}

fn ir_avancar(this: &mut Seletor, cx: &mut Context<Seletor>) {
    this.go_forward();
    cx.notify();
}

fn subir(this: &mut Seletor, cx: &mut Context<Seletor>) {
    this.subir();
    cx.notify();
}

fn criar_pasta(this: &mut Seletor, cx: &mut Context<Seletor>) {
    this.editor = Some(Editor::nova(&this.dir));
    cx.notify();
}

fn segmentos(dir: &Path) -> Vec<PathBuf> {
    let mut lista = vec![PathBuf::from("/")];
    let mut atual = PathBuf::from("/");
    for componente in dir.components() {
        if let std::path::Component::Normal(os) = componente {
            atual = atual.join(os);
            lista.push(atual.clone());
        }
    }
    lista
}

fn breadcrumb(seletor: &Seletor, cx: &mut Context<Seletor>) -> gpui::Stateful<gpui::Div> {
    let partes = segmentos(&seletor.dir);
    let ultimo = partes.len().saturating_sub(1);

    let mut barra = div()
        .id("breadcrumb")
        .flex_1()
        .min_w_0()
        .flex()
        .flex_row()
        .items_center()
        .gap_1()
        .px_2()
        .py_1()
        .rounded_md()
        .bg(bg_window())
        .border_1()
        .border_color(border_subtle())
        .overflow_hidden();

    for (indice, parte) in partes.into_iter().enumerate() {
        let atual = indice == ultimo;
        let rotulo = if parte == Path::new("/") {
            "/".to_string()
        } else {
            parte
                .file_name()
                .map(|n| n.to_string_lossy().into_owned())
                .unwrap_or_default()
        };
        let destino = parte.clone();

        let mut botao = div()
            .id(SharedString::from(format!("crumb-{indice}")))
            .px_1()
            .rounded_md()
            .text_sm()
            .when(!atual, |s| {
                s.text_color(text_secondary())
                    .cursor_pointer()
                    .hover(|s| s.bg(bg_hover()))
            })
            .when(atual, |s| s.text_color(text_primary()))
            .on_mouse_down(
                MouseButton::Left,
                cx.listener(move |this, _ev, _, cx| {
                    this.entrar(destino.clone());
                    cx.notify();
                }),
            )
            .child(SharedString::from(rotulo));

        if atual {
            botao = botao.font_weight(gpui::FontWeight::SEMIBOLD);
        }
        barra = barra.child(botao);

        if !atual {
            barra = barra.child(
                svg()
                    .path("chevron-right.svg")
                    .size(px(12.0))
                    .text_color(text_disabled()),
            );
        }
    }

    barra
}

pub fn render_toolbar(seletor: &Seletor, cx: &mut Context<Seletor>) -> gpui::Stateful<gpui::Div> {
    div()
        .id("toolbar")
        .flex()
        .flex_row()
        .items_center()
        .gap_2()
        .px_3()
        .h(px(48.0))
        .bg(bg_sidebar())
        .border_b_1()
        .border_color(border_subtle())
        .child(nav_button("chevron-left.svg", seletor.can_back(), cx, ir_voltar))
        .child(nav_button(
            "chevron-right.svg",
            seletor.can_forward(),
            cx,
            ir_avancar,
        ))
        .child(nav_button("chevron-up.svg", true, cx, subir))
        .child(breadcrumb(seletor, cx))
        .child(nav_button("plus.svg", true, cx, criar_pasta))
}
