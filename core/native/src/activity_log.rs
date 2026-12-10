use std::fs::{self, OpenOptions};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Mutex, RwLock};
use std::time::{SystemTime, UNIX_EPOCH};

use pyo3::prelude::*;

use crate::runtime;

const TAGS: &[&str] = &[
    "desfez",
    "refez",
    "novo projeto",
    "recente",
    "git",
    "ativo",
    "desativou",
    "plugin",
    "carregou",
    "abriu",
    "alerta",
    "falha",
    "okay",
    "alterou",
    "solicitou",
    "plugin - core",
    "deletou",
    "saiu",
    "tocou mister-egg",
    "escondeu sidebar",
    "exibiu",
    "core",
    "ui",
    "tool-nth",
    "fatal",
    "salvando",
    "descartando",
    "GIT - branch",
    "infor",
    "lsp",
    "configurando",
    "verificando",
    "validando",
    "???",
    "falha - plugin",
    "erro",
    "pedido",
    "questionando",
    "iniciou",
];

const ESTADOS: &[&str] = &["okay", "alerta", "falha", "erro", "fatal", "infor"];

const SINAIS: &[&str] = &["+", "~", "-", "!", "="];

const CAMINHO_PADRAO: &[&str] = &["logs", "atividade.log"];
const DETALHE_MAXIMO: usize = 200;
const CABECA_DO_TOKEN: &[char] = &['"', '\'', '(', '[', '{', '<'];
const CAUDA_DO_TOKEN: &[char] = &['"', '\'', ')', ']', '}', '>', ',', ';', ':', '.', '!'];

static ARQUIVO: RwLock<Option<PathBuf>> = RwLock::new(None);
static ESCRITA: Mutex<()> = Mutex::new(());
static SEQUENCIA: AtomicU64 = AtomicU64::new(0);

fn agora() -> (String, String) {
    let segundos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|decorrido| decorrido.as_secs() as libc::time_t)
        .unwrap_or(0);
    let mut partes: libc::tm = unsafe { std::mem::zeroed() };
    unsafe { libc::localtime_r(&segundos, &mut partes) };
    (
        format!(
            "{:04}-{:02}-{:02}",
            partes.tm_year + 1900,
            partes.tm_mon + 1,
            partes.tm_mday
        ),
        format!(
            "{:02}:{:02}:{:02}",
            partes.tm_hour, partes.tm_min, partes.tm_sec
        ),
    )
}

fn formatar_duracao(segundos: f64) -> String {
    if !segundos.is_finite() || segundos < 0.0 {
        return "0ms".to_string();
    }
    if segundos < 1.0 {
        return format!("{}ms", (segundos * 1000.0).round() as u64);
    }
    format!("{:.2}s", segundos)
}

fn normalizar_tag(lista: &[&str], valor: &str) -> String {
    let alvo = valor.trim();
    if lista.iter().any(|tag| *tag == alvo) {
        return format!("[{}]", alvo);
    }
    "[???]".to_string()
}

fn normalizar_sinal(valor: &str) -> String {
    let alvo = valor.trim();
    if SINAIS.iter().any(|sinal| *sinal == alvo) {
        return alvo.to_string();
    }
    "=".to_string()
}

fn identificador_unico() -> String {
    let contador = SEQUENCIA.fetch_add(1, Ordering::Relaxed);
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|decorrido| decorrido.as_nanos() as u64)
        .unwrap_or(0);
    let mistura = nanos ^ contador.wrapping_mul(0x9E37_79B9_7F4A_7C15);
    format!("{:06x}", mistura & 0x00FF_FFFF)
}

fn identificador_do_caminho(caminho: &str) -> String {
    let mut hash: u32 = 0x811C_9DC5;
    for byte in caminho.bytes() {
        hash ^= u32::from(byte);
        hash = hash.wrapping_mul(0x0100_0193);
    }
    format!("{:06x}", hash & 0x00FF_FFFF)
}

fn censurar_caminho(caminho: &str) -> String {
    let sem_barra_final = caminho.trim_end_matches('/');
    let nome = runtime::basename(sem_barra_final);
    let nome = if nome.is_empty() {
        "projeto".to_string()
    } else {
        nome
    };
    format!(
        "H/#####/#####/{} [{}]",
        nome,
        identificador_do_caminho(sem_barra_final)
    )
}

fn censurar_token(token: &str) -> String {
    let inicio = token
        .find(|caractere: char| !CABECA_DO_TOKEN.contains(&caractere))
        .unwrap_or(token.len());
    let cabeca = &token[..inicio];
    let corpo = &token[inicio..];
    let fim = corpo
        .rfind(|caractere: char| !CAUDA_DO_TOKEN.contains(&caractere))
        .map(|indice| {
            indice
                + corpo[indice..]
                    .chars()
                    .next()
                    .map(|caractere| caractere.len_utf8())
                    .unwrap_or(0)
        })
        .unwrap_or(corpo.len());
    let meio = &corpo[..fim];
    let cauda = &corpo[fim..];
    if !meio.starts_with('/') || meio.matches('/').count() < 2 {
        return token.to_string();
    }
    format!("{}{}{}", cabeca, censurar_caminho(meio), cauda)
}

fn truncar(texto: &str) -> String {
    if texto.chars().count() <= DETALHE_MAXIMO {
        return texto.to_string();
    }
    let mut saida: String = texto
        .chars()
        .take(DETALHE_MAXIMO.saturating_sub(1))
        .collect();
    saida.push('…');
    saida
}

fn limpar_detalhe(detalhe: &str) -> String {
    let raiz = runtime::os_path(&runtime::project_root());
    let base = if raiz.len() > 1 {
        detalhe.replace(&raiz, &censurar_caminho(&raiz))
    } else {
        detalhe.to_string()
    };
    let censurado: Vec<String> = base
        .split_whitespace()
        .map(censurar_token)
        .collect();
    truncar(&censurado.join(" "))
}

fn formatar_linha(
    data: &str,
    hora: &str,
    sinal: &str,
    acao: &str,
    estado: &str,
    duracao: f64,
    detalhe: &str,
    id: &str,
) -> String {
    format!(
        "{} / {} | {}{} - {} {} '{}' <{}>",
        data,
        hora,
        sinal,
        acao,
        formatar_duracao(duracao),
        estado,
        detalhe,
        id
    )
}

fn arquivo_resolvido() -> PathBuf {
    ARQUIVO
        .read()
        .unwrap_or_else(|travado| travado.into_inner())
        .clone()
        .unwrap_or_else(|| runtime::path_from_root(CAMINHO_PADRAO))
}

fn escrever(alvo: &Path, linha: &str) -> std::io::Result<()> {
    let _trava = ESCRITA
        .lock()
        .unwrap_or_else(|travado| travado.into_inner());
    if let Some(pai) = alvo.parent() {
        fs::create_dir_all(pai)?;
    }
    let mut arquivo = OpenOptions::new().create(true).append(true).open(alvo)?;
    writeln!(arquivo, "{}", linha)?;
    Ok(())
}

pub(crate) fn gravar(
    action: &str,
    state: &str,
    duration: f64,
    detail: &str,
    signal: &str,
) -> String {
    let alvo = ARQUIVO
        .read()
        .unwrap_or_else(|travado| travado.into_inner())
        .clone();
    let Some(alvo) = alvo else {
        return String::new();
    };
    let (data, hora) = agora();
    let acao = normalizar_tag(TAGS, action);
    let estado = normalizar_tag(ESTADOS, state);
    let sinal = normalizar_sinal(signal);
    let detalhe = limpar_detalhe(detail);
    let id = identificador_unico();
    let linha = formatar_linha(&data, &hora, &sinal, &acao, &estado, duration, &detalhe, &id);
    if let Err(erro) = escrever(&alvo, &linha) {
        println!(
            "[ActivityLog] Falha ao gravar em {}: {}",
            runtime::os_path(&alvo),
            erro
        );
    }
    linha
}

fn gravar_carregamento(origin: &str, name: &str, duration: f64, error: Option<&str>) -> String {
    let base = format!("{}: {}", origin, name);
    match error {
        Some(erro) => gravar(
            "falha - plugin",
            "erro",
            duration,
            &format!("{} — {}", base, erro),
            "!",
        ),
        None => gravar("carregou", "infor", duration, &base, "+"),
    }
}

fn iniciar(caminho: Option<String>) -> String {
    let alvo = match caminho {
        Some(caminho) if !caminho.trim().is_empty() => PathBuf::from(caminho),
        _ => runtime::path_from_root(CAMINHO_PADRAO),
    };
    if let Some(pai) = alvo.parent() {
        let _ = fs::create_dir_all(pai);
    }
    *ARQUIVO
        .write()
        .unwrap_or_else(|travado| travado.into_inner()) = Some(alvo.clone());
    runtime::os_path(&alvo)
}

fn ler(quantity: Option<usize>) -> Vec<String> {
    let alvo = arquivo_resolvido();
    let Ok(conteudo) = fs::read_to_string(&alvo) else {
        return Vec::new();
    };
    let limite = quantity.unwrap_or(200).max(1);
    let linhas: Vec<&str> = conteudo
        .lines()
        .filter(|linha| !linha.trim().is_empty())
        .collect();
    let inicio = linhas.len().saturating_sub(limite);
    linhas[inicio..]
        .iter()
        .map(|linha| (*linha).to_string())
        .collect()
}

fn caminho_do_arquivo() -> String {
    runtime::os_path(&arquivo_resolvido())
}

#[pyclass]
pub struct ActivityLog;

#[pymethods]
impl ActivityLog {
    #[staticmethod]
    #[pyo3(signature = (caminho = None))]
    fn start(caminho: Option<String>) -> String {
        iniciar(caminho)
    }

    #[staticmethod]
    #[pyo3(signature = (action, state, duration = 0.0, detail = "", signal = "="))]
    fn record(action: &str, state: &str, duration: f64, detail: &str, signal: &str) -> String {
        gravar(action, state, duration, detail, signal)
    }

    #[staticmethod]
    #[pyo3(signature = (origin, name, duration, error = None))]
    fn record_plugin_load(
        py: Python<'_>,
        origin: &str,
        name: &str,
        duration: f64,
        error: Option<Py<PyAny>>,
    ) -> String {
        let texto = match error {
            Some(erro) => Some(
                erro.bind(py)
                    .str()
                    .map(|valor| valor.to_string())
                    .unwrap_or_else(|_| "?".to_string()),
            ),
            None => None,
        };
        gravar_carregamento(origin, name, duration, texto.as_deref())
    }

    #[staticmethod]
    #[pyo3(signature = (quantity = None))]
    fn read(quantity: Option<usize>) -> Vec<String> {
        ler(quantity)
    }

    #[staticmethod]
    fn path() -> String {
        caminho_do_arquivo()
    }

    #[staticmethod]
    fn censor(path: &str) -> String {
        censurar_caminho(path)
    }
}

pub fn register(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<ActivityLog>()?;
    Ok(())
}

#[cfg(test)]
mod testes {
    use super::*;
    use crate::teste_util::{dir_temporario, lock_global};

    fn com_arquivo(rotulo: &str, teste: impl FnOnce(&Path)) {
        let _guarda = lock_global();
        let diretorio = dir_temporario(rotulo);
        let alvo = diretorio.join("atividade.log");
        iniciar(Some(alvo.to_string_lossy().into_owned()));
        teste(&alvo);
        *ARQUIVO.write().unwrap_or_else(|travado| travado.into_inner()) = None;
    }

    #[test]
    fn grava_linha_no_formato_e_devolve_o_que_gravou() {
        com_arquivo("log_formato", |_alvo| {
            let linha = gravar("abriu", "okay", 0.42, "janela principal", "+");
            assert!(linha.contains(" | +[abriu] - 420ms [okay] 'janela principal' <"));
            assert_eq!(linha.len(), linha.trim().len());
        });
    }

    #[test]
    fn le_somente_as_ultimas_linhas_pedidas() {
        com_arquivo("log_leitura", |_alvo| {
            for indice in 0..5 {
                gravar("alterou", "infor", 0.0, &format!("evento {}", indice), "=");
            }
            let lidas = ler(Some(2));
            assert_eq!(lidas.len(), 2);
            assert!(!lidas.iter().any(|linha| linha.contains("'evento 0'")));
            assert!(!lidas.iter().any(|linha| linha.contains("'evento 1'")));
            assert!(lidas.iter().all(|linha| linha.contains(" | =[")));
        });
    }

    #[test]
    fn tag_e_estado_fora_do_vocabulario_viram_interrogacao() {
        com_arquivo("log_interrogacao", |_alvo| {
            let linha = gravar("inventado", "inventado", 1.5, "x", "x");
            assert!(linha.contains("| =[???] - 1.50s [???] 'x' <"));
        });
    }

    #[test]
    fn sem_start_nada_e_gravado() {
        let _guarda = lock_global();
        *ARQUIVO.write().unwrap_or_else(|travado| travado.into_inner()) = None;
        assert_eq!(gravar("abriu", "okay", 0.0, "x", "+"), "");
        assert_eq!(ler(None).len(), 0);
    }

    #[test]
    fn caminho_do_projeto_vira_mascara_com_identificador() {
        let mascarado = censurar_caminho("/home/john/Projetos/notohiis");
        assert!(mascarado.starts_with("H/#####/#####/notohiis ["));
        assert!(mascarado.ends_with(']'));
        assert_eq!(censurar_caminho("/home/john/Projetos/notohiis"), mascarado);
        assert!(censurar_caminho("/outro/lugar/qualquer")
            .starts_with("H/#####/#####/qualquer ["));
    }

    #[test]
    fn detalhe_absoluto_e_apagado_e_o_relativo_fica() {
        let limpo = limpar_detalhe("abriu /home/john/Projetos/notohiis/main.py agora");
        assert!(!limpo.contains("/home/john"));
        assert!(limpo.starts_with("abriu H/#####/#####/main.py ["));
        assert!(limpo.ends_with(" agora"));
        let relativo = limpar_detalhe("arquivo core/native/src/lib.rs");
        assert_eq!(relativo, "arquivo core/native/src/lib.rs");
    }

    #[test]
    fn detalhe_longo_e_truncado() {
        let longo = "x".repeat(500);
        let limpo = limpar_detalhe(&longo);
        assert_eq!(limpo.chars().count(), DETALHE_MAXIMO);
        assert!(limpo.ends_with('…'));
    }

    #[test]
    fn duracao_usa_milisegundos_ate_um_segundo() {
        assert_eq!(formatar_duracao(0.0), "0ms");
        assert_eq!(formatar_duracao(0.42), "420ms");
        assert_eq!(formatar_duracao(1.5), "1.50s");
        assert_eq!(formatar_duracao(-1.0), "0ms");
        assert_eq!(formatar_duracao(f64::NAN), "0ms");
    }

    #[test]
    fn carregamento_de_plugin_usa_sucesso_ou_falha() {
        com_arquivo("log_plugin", |_alvo| {
            let ok = gravar_carregamento("core", "git_plugin", 0.01, None);
            assert!(ok.contains("| +[carregou] - 10ms [infor] 'core: git_plugin' <"));
            let falhou = gravar_carregamento("bloco", "NTH-x", 0.02, Some("quebrou"));
            assert!(
                falhou.contains("| ![falha - plugin] - 20ms [erro] 'bloco: NTH-x — quebrou' <")
            );
        });
    }
}
