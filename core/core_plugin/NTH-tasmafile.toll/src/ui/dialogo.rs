use gpui::prelude::*;
use gpui::{div, hsla, px, Context, FontWeight, MouseButton, SharedString};

use crate::estado::Seletor;
use crate::tema::*;

pub fn render_dialogo(
    seletor: &Seletor,
    cx: &mut Context<Seletor>,
) -> Option<gpui::Stateful<gpui::Div>> {
    let editor = seletor.editor.as_ref()?;
    let antes = SharedString::from(editor.texto[..editor.cursor].to_string());
    let depois = SharedString::from(editor.texto[editor.cursor..].to_string());

    let mut painel = div()
        .id("dialog-panel")
        .w(px(420.0))
        .flex()
        .flex_col()
        .gap_3()
        .p_4()
        .rounded_lg()
        .bg(bg_panel())
        .border_1()
        .border_color(border_subtle())
        .shadow_lg()
        .on_mouse_down(MouseButton::Left, cx.listener(|_this, _ev, _, cx| {
            cx.stop_propagation();
        }));

    painel = painel
        .child(
            div()
                .text_base()
                .font_weight(FontWeight::SEMIBOLD)
                .child("Nova pasta"),
        )
        .child(
            div()
                .flex()
                .flex_row()
                .items_center()
                .px_2()
                .py_1()
                .rounded_md()
                .bg(bg_window())
                .border_1()
                .border_color(accent())
                .child(div().text_sm().child(antes))
                .child(div().w(px(1.0)).h(px(14.0)).bg(accent()))
                .child(div().text_sm().child(depois)),
        );

    if let Some(mensagem) = &editor.erro {
        painel = painel.child(
            div()
                .text_xs()
                .text_color(danger())
                .child(SharedString::from(mensagem.clone())),
        );
    }

    painel = painel.child(
        div()
            .flex()
            .flex_row()
            .items_center()
            .justify_between()
            .child(
                div()
                    .text_xs()
                    .text_color(text_secondary())
                    .child("Enter cria, Esc cancela"),
            )
            .child(
                div()
                    .flex()
                    .flex_row()
                    .gap_2()
                    .child(
                        div()
                            .id("dlg-cancelar")
                            .px_3()
                            .py_1()
                            .rounded_md()
                            .text_sm()
                            .border_1()
                            .border_color(border_subtle())
                            .text_color(text_secondary())
                            .cursor_pointer()
                            .hover(|s| s.bg(bg_hover()))
                            .on_mouse_down(
                                MouseButton::Left,
                                cx.listener(|this, _ev, _, cx| {
                                    this.fechar_editor(cx);
                                }),
                            )
                            .child("Cancelar"),
                    )
                    .child(
                        div()
                            .id("dlg-criar")
                            .px_3()
                            .py_1()
                            .rounded_md()
                            .text_sm()
                            .bg(accent())
                            .text_color(gpui::white())
                            .cursor_pointer()
                            .on_mouse_down(
                                MouseButton::Left,
                                cx.listener(|this, _ev, _, cx| {
                                    this.confirmar_nova_pasta(cx);
                                }),
                            )
                            .child("Criar"),
                    ),
            ),
    );

    Some(
        div()
            .id("dialog-overlay")
            .absolute()
            .inset_0()
            .flex()
            .items_center()
            .justify_center()
            .bg(hsla(0.0, 0.0, 0.0, 0.5))
            .child(painel),
    )
}
