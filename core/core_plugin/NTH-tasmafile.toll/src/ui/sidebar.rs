use gpui::prelude::*;
use gpui::{div, img, px, Context, MouseButton, SharedString};

use crate::navegacao;
use crate::estado::Seletor;
use crate::tema::*;

pub fn render_sidebar(seletor: &Seletor, cx: &mut Context<Seletor>) -> gpui::Stateful<gpui::Div> {
    let mut barra = div()
        .id("sidebar")
        .w(px(200.0))
        .flex()
        .flex_col()
        .gap_1()
        .px_2()
        .py_2()
        .bg(bg_sidebar())
        .border_r_1()
        .border_color(border_subtle())
        .overflow_y_scroll();

    barra = barra.child(
        div()
            .px_2()
            .pb_1()
            .text_xs()
            .text_color(text_secondary())
            .child("Acesso rápido"),
    );

    for lugar in navegacao::lugares() {
        let ativo = lugar.caminho == seletor.dir;
        let destino = lugar.caminho.clone();
        let icone = lugar.icone;

        let item = div()
            .id(SharedString::from(format!("lugar-{}", lugar.rotulo)))
            .flex()
            .flex_row()
            .items_center()
            .gap_2()
            .px_2()
            .py_1()
            .rounded_md()
            .text_sm()
            .when(ativo, |s| s.bg(bg_selected()))
            .when(!ativo, |s| s.hover(|s| s.bg(bg_hover())))
            .text_color(text_primary())
            .cursor_pointer()
            .on_mouse_down(
                MouseButton::Left,
                cx.listener(move |this, _ev, _, cx| {
                    this.entrar(destino.clone());
                    cx.notify();
                }),
            )
            .child(img(SharedString::from(icone)).size(px(16.0)))
            .child(
                div()
                    .flex_1()
                    .min_w_0()
                    .overflow_hidden()
                    .child(SharedString::from(lugar.rotulo)),
            );

        barra = barra.child(item);
    }

    barra
}
