import io
import os
import shutil
import subprocess

from PIL import Image

PASTA_ICONES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
TAMANHO_PADRAO = 20
ICONE_GENERICO = "document"
ICONE_PASTA_GENERICA = "folder-other"

APELIDOS = {
    "py": "python", "pyw": "python", "pyi": "python",
    "js": "javascript", "mjs": "javascript", "cjs": "javascript",
    "jsx": "react", "tsx": "react",
    "ts": "typescript", "mts": "typescript", "cts": "typescript",
    "rb": "ruby", "rs": "rust",
    "kt": "kotlin", "kts": "kotlin",
    "cs": "csharp", "fs": "fsharp",
    "pl": "perl", "pm": "perl",
    "ex": "elixir", "exs": "elixir",
    "hs": "haskell", "clj": "clojure", "cljs": "clojure",
    "jl": "julia", "erl": "erlang", "hrl": "erlang",
    "md": "markdown", "yml": "yaml", "htm": "html", "jsonc": "json",
    "scss": "sass",
    "ini": "settings", "cfg": "settings", "conf": "settings",
    "properties": "settings", "env": "settings",
    "sh": "console", "bash": "console", "zsh": "console", "fish": "console",
    "ps1": "powershell", "psm1": "powershell",
    "bat": "powershell", "cmd": "powershell",
    "so": "dll",
    "png": "image", "jpg": "image", "jpeg": "image", "gif": "image",
    "webp": "image", "bmp": "image", "ico": "image",
    "tif": "image", "tiff": "image", "svgz": "svg",
    "mp3": "audio", "wav": "audio", "flac": "audio", "ogg": "audio",
    "m4a": "audio", "aac": "audio", "wma": "audio", "opus": "audio",
    "mp4": "video", "mkv": "video", "avi": "video", "mov": "video",
    "webm": "video", "flv": "video", "m4v": "video",
    "tar": "zip", "gz": "zip", "tgz": "zip", "bz2": "zip",
    "xz": "zip", "rar": "zip", "7z": "zip", "zst": "zip",
    "doc": "word", "docx": "word", "rtf": "word", "odt": "word",
    "ppt": "powerpoint", "pptx": "powerpoint", "odp": "powerpoint",
    "xls": "table", "xlsx": "table", "csv": "table",
    "tsv": "table", "ods": "table",
    "sql": "database", "sqlite": "database",
    "db": "database", "mdb": "database",
    "gitignore": "git", "gitattributes": "git", "gitmodules": "git",
    "dockerfile": "docker", "gnumakefile": "makefile",
    "cmakelists": "cmake", "licence": "license", "copying": "license",
    "gemfile": "gemfile", "vagrantfile": "vagrant", "justfile": "just",
    "taskfile": "taskfile", "eslintrc": "eslint", "prettierrc": "prettier",
    "babelrc": "babel", "npmrc": "npm", "yarnrc": "yarn",
    "pyx": "python",
    "edn": "clojure", "fsx": "fsharp",
    "ml": "ocaml", "mli": "ocaml",
    "m": "objective-c", "mm": "objective-c",
    "f": "fortran", "f90": "fortran", "f95": "fortran", "for": "fortran",
    "d": "d", "cr": "crystal", "nix": "nix",
    "tf": "terraform", "tfvars": "terraform",
    "proto": "proto", "graphql": "graphql", "gql": "graphql",
    "prisma": "prisma", "sol": "solidity",
    "wasm": "webassembly", "wat": "webassembly",
    "nim": "nim", "odin": "odin", "v": "vlang", "zig": "zig",
    "hx": "haxe", "gleam": "gleam", "rkt": "racket",
    "scm": "scheme", "ss": "scheme", "tcl": "tcl",
    "sv": "verilog", "svh": "verilog", "vhd": "verilog",
    "pde": "processing", "gd": "godot", "asm": "assembly",
    "coffee": "coffee", "litcoffee": "coffee", "elm": "elm",
    "purs": "purescript",
    "pas": "pascal", "pp": "pascal", "dpr": "pascal",
    "cob": "cobol", "cbl": "cobol", "pro": "prolog",
    "sas": "sas", "mat": "matlab", "sbt": "scala",
    "mdx": "mdx", "adoc": "asciidoc", "asciidoc": "asciidoc",
    "tex": "tex", "bib": "bibliography",
    "xhtml": "html", "dtd": "xml", "xsl": "xml", "xslt": "xml", "xsd": "xml",
    "hbs": "handlebars", "njk": "nunjucks", "jade": "pug",
    "haml": "haml", "slim": "slim", "twig": "twig", "jinja": "jinja",
    "liquid": "liquid", "razor": "razor", "cshtml": "razor",
    "mjml": "mjml", "marko": "markojs",
    "plist": "settings",
    "dylib": "dll", "class": "javaclass", "war": "jar",
    "apk": "android", "aab": "android", "snap": "snapcraft",
    "avif": "image", "heic": "image", "raw": "image",
    "psd": "adobe-photoshop", "ai": "adobe-illustrator", "eps": "adobe-illustrator",
    "sketch": "sketch", "fig": "figma", "drawio": "drawio",
    "ape": "audio", "wmv": "video", "mpg": "video",
    "mpeg": "video", "3gp": "video",
    "lz": "zip", "lzma": "zip", "lz4": "zip", "cab": "zip",
    "mobi": "epub", "azw3": "epub", "fb2": "epub", "key": "key",
    "srt": "subtitles", "vtt": "subtitles", "ass": "subtitles", "ssa": "subtitles",
    "styl": "stylus", "ng": "angular",
}

_cache_caminho = {}
_cache_imagem = {}
_cache_ctk = {}


def _norm(chave):
    return (chave or "").lower().lstrip(".")


def extensao_do(nome):
    return os.path.splitext(os.path.basename(nome or ""))[1].lower()


def nome_sem_extensao(nome):
    return os.path.splitext(os.path.basename(nome or ""))[0].lower()


def chaves_de(nome):
    ext = extensao_do(nome)
    stem = nome_sem_extensao(nome)
    candidatos = (ext, APELIDOS.get(_norm(ext)), stem, APELIDOS.get(_norm(stem)))
    saida = []
    for chave in candidatos:
        chave = _norm(chave)
        if chave and chave not in saida:
            saida.append(chave)
    return saida


def _resolver(chave):
    if chave in _cache_caminho:
        return _cache_caminho[chave]
    caminho = os.path.join(PASTA_ICONES, chave + ".svg")
    achado = caminho if os.path.isfile(caminho) else None
    _cache_caminho[chave] = achado
    return achado


def caminho_do_icone(nome):
    for chave in chaves_de(nome):
        achado = _resolver(chave)
        if achado:
            return achado
    return None


APELIDOS_PASTA = {
    "img": "images", "image": "images", "imagens": "images",
    "doc": "docs", "documento": "docs", "documentos": "docs",
    "downloads": "download", "baixados": "download",
    "teste": "test", "testes": "test", "spec": "test", "specs": "test",
    "fonte": "font", "fontes": "font", "fonts": "font",
    "videos": "video", "audios": "audio",
    "configs": "config", "configuration": "config", "configuracoes": "config",
    "util": "utils", "utilities": "utils",
    "libs": "lib", "biblioteca": "lib", "bibliotecas": "lib",
    "node_modules": "node",
    "source": "src", "sources": "src", "codigo": "src", "codigos": "src",
    "nucleo": "core", "kernel": "core",
    "interface": "ui", "interfaces": "ui", "frontend": "ui",
    "icon": "svg", "icons": "svg", "icones": "svg",
    "tema": "theme", "temas": "theme", "themes": "theme",
    "plugins": "plugin", "extensoes": "plugin",
    "build": "dist", "out": "dist", "output": "dist", "saida": "dist",
    "static": "public", "estaticos": "public",
    "inicio": "home", "raiz": "home",
    "mac": "macos", "win": "windows",
    "js": "javascript", "ts": "typescript", "py": "python",
    "logs": "log", "tmp": "temp", "temporarios": "temp",
    "backups": "backup",
    "repo": "repository", "repositorio": "repository", "repositorios": "repository",
    "imagens": "images",
    "__pycache__": "python",
    "ingestion": "import",
    "model": "molecule", "models": "molecule",
    "schema": "json", "schemas": "json",
    "service": "server", "services": "server",
    "router": "routes", "routers": "routes",
    "venv": "packages",
    "env": "config",
    "backend": "api",
    "db": "database", "data": "database",
    "lang": "i18n", "locales": "i18n",
    "common": "shared",
    "vendor": "lib",
    "photos": "images",
    "cache": "temp",
    "repositories": "repository",
    "workspace": "project",
}


def caminho_de_pasta(nome):
    chave = _norm(nome)
    if not chave:
        return None
    chaves = [chave]
    if chave.endswith("s") and not chave.endswith("ss"):
        chaves.append(chave[:-1])
    alvo = APELIDOS_PASTA.get(chave)
    if alvo:
        chaves.append(alvo)
    for candidata in chaves:
        achado = _resolver("folder-" + candidata)
        if achado:
            return achado
    return _resolver(ICONE_PASTA_GENERICA)


def existe(nome):
    return caminho_do_icone(nome) is not None


def _quadrado(imagem, tamanho):
    if imagem.width > tamanho or imagem.height > tamanho:
        escala = min(tamanho / imagem.width, tamanho / imagem.height)
        novas_dim = (
            max(1, int(imagem.width * escala)),
            max(1, int(imagem.height * escala)),
        )
        imagem = imagem.resize(novas_dim, Image.LANCZOS)
    if imagem.size == (tamanho, tamanho):
        return imagem
    fundo = Image.new("RGBA", (tamanho, tamanho), (0, 0, 0, 0))
    x = (tamanho - imagem.width) // 2
    y = (tamanho - imagem.height) // 2
    fundo.paste(imagem, (x, y), imagem)
    return fundo


def _com_cairosvg(caminho, tamanho):
    import cairosvg
    dados = cairosvg.svg2png(url=caminho, output_width=tamanho)
    return Image.open(io.BytesIO(dados)).convert("RGBA")


def _com_svglib(caminho, tamanho):
    from svglib.svglib import svg2rlg
    from reportlab.graphics import renderPM
    desenho = svg2rlg(caminho)
    if desenho is None:
        return None
    dados = renderPM.drawToString(desenho, fmt="PNG")
    return Image.open(io.BytesIO(dados)).convert("RGBA")


def _com_rsvg(caminho, tamanho):
    binario = shutil.which("rsvg-convert")
    if not binario:
        return None
    saida = subprocess.run(
        [binario, "-w", str(tamanho), caminho],
        capture_output=True, timeout=15,
    )
    if not saida.stdout:
        return None
    return Image.open(io.BytesIO(saida.stdout)).convert("RGBA")


def _renderizar(caminho, tamanho):
    for rotina in (_com_cairosvg, _com_svglib, _com_rsvg):
        try:
            imagem = rotina(caminho, tamanho)
            if imagem is not None:
                return _quadrado(imagem, tamanho)
        except Exception:
            continue
    return None


def _renderizada(caminho, tamanho):
    chave = (os.path.basename(caminho), int(tamanho))
    if chave in _cache_imagem:
        return _cache_imagem[chave]
    renderizada = _renderizar(caminho, int(tamanho))
    _cache_imagem[chave] = renderizada
    return renderizada


def _ctk_de(caminho, tamanho):
    if not caminho:
        return None
    base = _renderizada(caminho, tamanho)
    if base is None:
        return None
    chave = (os.path.basename(caminho), int(tamanho))
    if chave in _cache_ctk:
        return _cache_ctk[chave]
    import customtkinter as ctk
    convertida = ctk.CTkImage(light_image=base, size=(int(tamanho), int(tamanho)))
    _cache_ctk[chave] = convertida
    return convertida


def imagem(nome, tamanho=TAMANHO_PADRAO):
    caminho = caminho_do_icone(nome) or _resolver(ICONE_GENERICO)
    if not caminho:
        return None
    return _renderizada(caminho, tamanho)


def imagem_pasta(nome, tamanho=TAMANHO_PADRAO):
    caminho = caminho_de_pasta(nome)
    if not caminho:
        return None
    return _renderizada(caminho, tamanho)


def imagem_ctk(nome, tamanho=TAMANHO_PADRAO):
    caminho = caminho_do_icone(nome) or _resolver(ICONE_GENERICO)
    return _ctk_de(caminho, tamanho)


def imagem_ctk_pasta(nome, tamanho=TAMANHO_PADRAO):
    return _ctk_de(caminho_de_pasta(nome), tamanho)


def limpar_cache():
    _cache_caminho.clear()
    _cache_imagem.clear()
    _cache_ctk.clear()
