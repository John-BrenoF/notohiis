use gpui::prelude::*;
use gpui::{div, img, px, Context, MouseButton, SharedString};

use crate::estado::Seletor;
use crate::tema::*;

pub fn render_file_area(seletor: &Seletor, cx: &mut Context<Seletor>) -> impl IntoElement {
    let mut lista = div()
        .id("file-area")
        .flex()
        .flex_1()
        .flex_col()
        .min_w_0()
        .min_h_0()
        .bg(bg_window())
        .overflow_y_scroll()
        .px_2()
        .py_1();

    if seletor.entradas.is_empty() {
        lista = lista.child(
            div()
                .p_4()
                .text_sm()
                .text_color(text_secondary())
                .child("nenhuma subpasta aqui — use + para criar uma"),
        );
    }

    for (indice, entrada) in seletor.entradas.iter().enumerate() {
        let caminho = entrada.path.clone();
        let nome = SharedString::from(entrada.display_name());
        let selecionada = indice == seletor.selecionado;

        let linha = div()
            .id(SharedString::from(format!("dir-{indice}")))
            .flex()
            .flex_row()
            .items_center()
            .gap_2()
            .px_2()
            .py_1()
            .rounded_md()
            .text_sm()
            .text_color(text_primary())
            .cursor_pointer()
            .when(selecionada, |s| s.bg(bg_selected()))
            .when(!selecionada, |s| s.hover(|s| s.bg(bg_hover())))
            .on_mouse_down(
                MouseButton::Left,
                cx.listener(move |this, _ev, _, cx| {
                    this.selecionado = indice;
                    this.entrar(caminho.clone());
                    cx.notify();
                }),
            )
            .child(img(SharedString::from("folder.svg")).size(px(16.0)))
            .child(
                div()
                    .flex_1()
                    .min_w_0()
                    .overflow_hidden()
                    .child(nome),
            );

        lista = lista.child(linha);
    }

    lista
}
