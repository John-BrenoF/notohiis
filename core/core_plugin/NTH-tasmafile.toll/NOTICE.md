# Aviso de código público

Partes deste plugin reaproveitam código do repositório público
**Tasmafile** — https://github.com/John-BrenoF/Tasmafile-filesystem.git
(licença MIT, conforme `Cargo.toml` do workspace).

## Arquivos reaproveitados

| Origem no Tasmafile | Destino neste plugin |
|---|---|
| `crates/tasma-core/src/entry.rs` | `src/core/entry.rs` |
| `crates/tasma-core/src/error.rs` | `src/core/error.rs` |
| `crates/tasma-core/src/scanner.rs` | `src/core/scanner.rs` |
| `crates/tasma-core/src/name_validation.rs` | `src/core/name_validation.rs` |
| `apps/tasmafile/src/main.rs` (bootstrap GPUI, `AssetSource`, `--ls`) | `src/main.rs`, `src/assets.rs` |
| `apps/tasmafile/src/main_window.rs` (layout raiz, `icon_img`, breadcrumb) | `src/ui/mod.rs`, `src/ui/toolbar.rs` |
| `apps/tasmafile/src/theme.rs` (tokens de cor) | `src/tema.rs` |
| `apps/tasmafile/src/ui/toolbar.rs` (botões de navegação, breadcrumb) | `src/ui/toolbar.rs` |
| `apps/tasmafile/src/ui/sidebar.rs` (itens de lugares) | `src/ui/sidebar.rs` |
| `apps/tasmafile/src/ui/status_bar.rs` (barra de status) | `src/ui/status.rs` |
| `apps/tasmafile/src/ui/file_list.rs` (linhas com ícone) | `src/ui/file_area.rs` |
| `apps/tasmafile/src/navigation.rs` (histórico voltar/avançar) | `src/estado.rs` |
| `apps/tasmafile/src/ui/editor.rs` (editor "Nova pasta") | `src/editor.rs`, `src/ui/dialogo.rs` |
| `apps/tasmafile/src/ui/dialogs.rs` (overlay do diálogo) | `src/ui/dialogo.rs` |
| `apps/tasmafile/src/input.rs` (normalização de teclas) | `src/estado.rs` |
| `apps/tasmafile/assets/folder.svg` | `assets/folder.svg` |
| `apps/tasmafile/assets/chevron-up.svg` | `assets/chevron-up.svg` |
| `apps/tasmafile/assets/chevron-left.svg` | `assets/chevron-left.svg` |
| `apps/tasmafile/assets/chevron-right.svg` | `assets/chevron-right.svg` |
| `apps/tasmafile/assets/home.svg` | `assets/home.svg` |
| `apps/tasmafile/assets/plus.svg` | `assets/plus.svg` |
| `apps/tasmafile/assets/folder-{desktop,documentos,downloads,imagens,musicas,videos}.svg` | `assets/` |

## Escopo

Seletor de projeto (Ctrl+O) do Notohiis: lista diretórios, navega entre eles,
cria pastas novas e devolve a pasta escolhida. Não foram reaproveitados recursos
sem uso aqui (cores de pasta, tags, busca, busca global, listagem de apps
flatpak, miniaturas, lixeira, operações de copiar/mover/excluir etc.).
