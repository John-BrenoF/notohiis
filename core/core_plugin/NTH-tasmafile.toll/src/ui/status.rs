use gpui::prelude::*;
use gpui::{div, px, Context, MouseButton, SharedString};

use crate::estado::Seletor;
use crate::tema::*;

fn botao(
    id: &'static str,
    rotulo: &'static str,
    primario: bool,
    cx: &mut Context<Seletor>,
    acao: fn(&mut Seletor, &mut Context<Seletor>),
) -> gpui::Stateful<gpui::Div> {
    let mut botao = div()
        .id(id)
        .px_3()
        .py_1()
        .rounded_md()
        .text_sm()
        .cursor_pointer()
        .on_mouse_down(MouseButton::Left, cx.listener(move |this, _ev, _, cx| acao(this, cx)))
        .child(rotulo);
    if primario {
        botao = botao.bg(accent()).text_color(gpui::white());
    } else {
        botao = botao
            .border_1()
            .border_color(border_subtle())
            .text_color(text_secondary())
            .hover(|s| s.bg(bg_hover()));
    }
    botao
}

pub fn render_status(seletor: &Seletor, cx: &mut Context<Seletor>) -> gpui::Stateful<gpui::Div> {
    let total = seletor.entradas.len();
    div()
        .id("status-bar")
        .flex()
        .flex_row()
        .items_center()
        .justify_between()
        .gap_3()
        .px_3()
        .h(px(32.0))
        .bg(bg_sidebar())
        .border_t_1()
        .border_color(border_subtle())
        .text_xs()
        .text_color(text_secondary())
        .child(SharedString::from(format!("{total} pastas")))
        .child(
            div()
                .flex()
                .flex_row()
                .items_center()
                .gap_2()
                .child(
                    div()
                        .hidden()
                        .child("Enter abre · Backspace sobe · N nova pasta"),
                )
                .child(botao("cancelar", "Cancelar", false, cx, Seletor::cancelar))
                .child(botao(
                    "abrir-esta-pasta",
                    "Abrir esta pasta",
                    true,
                    cx,
                    Seletor::confirmar_pasta,
                )),
        )
}
