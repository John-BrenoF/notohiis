pub mod dialogo;
pub mod file_area;
pub mod sidebar;
pub mod status;
pub mod toolbar;

use gpui::prelude::*;
use gpui::{div, Context, KeyDownEvent, Render, Window};

use crate::estado::Seletor;
use crate::tema::*;

impl Render for Seletor {
    fn render(&mut self, _window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let mut raiz = div()
            .id("tasmafile-root")
            .track_focus(&self.focus_handle)
            .on_key_down(cx.listener(|this, ev: &KeyDownEvent, _w, cx| {
                this.tecla(ev, cx);
            }))
            .size_full()
            .flex()
            .flex_col()
            .bg(bg_window())
            .text_color(text_primary())
            .child(toolbar::render_toolbar(self, cx))
            .child(
                div()
                    .flex()
                    .flex_row()
                    .flex_1()
                    .min_h_0()
                    .child(sidebar::render_sidebar(self, cx))
                    .child(file_area::render_file_area(self, cx)),
            )
            .child(status::render_status(self, cx));

        if let Some(dialog) = dialogo::render_dialogo(self, cx) {
            raiz = raiz.child(dialog);
        }

        raiz
    }
}
