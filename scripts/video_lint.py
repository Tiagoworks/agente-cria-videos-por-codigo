#!/usr/bin/env python3
"""Linter deterministico para composicoes de video programatico (HTML/CSS/JS/TS).

Valida regras de determinismo, contrato de busca por quadro e armadilhas
comuns de renderizacao headless antes de gastar tempo no FFmpeg.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VALID_EXTS = {".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".css"}
JS_EXTS = {".js", ".mjs", ".cjs", ".ts", ".tsx"}
HTML_EXTS = {".html", ".htm"}
NON_JS_SCRIPT_TYPES = {
    "application/json",
    "application/ld+json",
    "importmap",
    "speculationrules",
    "text/plain",
}

TAG_SCRIPT_RE = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.IGNORECASE | re.DOTALL)
TAG_STYLE_RE = re.compile(r"<style\b[^>]*>(.*?)</style\s*>", re.IGNORECASE | re.DOTALL)
SCRIPT_SRC_RE = re.compile(r"""\bsrc\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)
SCRIPT_TYPE_RE = re.compile(r"""\btype\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)

TIMER_RE = re.compile(
    r"(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?(setTimeout|setInterval)\s*\("
)
WALL_CLOCK_RE = re.compile(
    r"(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?(Date\.now|performance\.now)\s*\("
)
MATH_RANDOM_RE = re.compile(
    r"(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?Math\.random\s*\("
)
REPEAT_INF_RE = re.compile(r"\brepeat\s*:\s*-\s*1(?!\d|\.\d)")
REPEAT_INF_QUOTED_RE = re.compile(r"""(?:[{,]|^)\s*['"]repeat['"]\s*:\s*-\s*1(?!\d|\.\d)""", re.MULTILINE)
FETCH_RE = re.compile(
    r"(?<!function\s)(?<![.\w$])(?:(?:window|globalThis|self)\s*\.\s*)?fetch\s*\("
)
GSAP_CALL_RE = re.compile(
    r"""\bgsap\s*\.\s*(?:set|to|from|fromTo)\s*\(\s*(['"`])\.clip\1\s*,""",
)
ROOT_CLIP_PROP_RE = re.compile(r"\b(?:autoAlpha|display|visibility)\s*:")
WEBGL_CONTEXT_RE = re.compile(
    r"""\bgetContext\s*\(\s*(['"`])webgl2?\1\s*(?:,)?""",
)
PRESERVE_TRUE_RE = re.compile(r"\bpreserveDrawingBuffer\s*:\s*(?:true|!0)\b")
PRESERVE_FALSE_RE = re.compile(r"\bpreserveDrawingBuffer\s*:\s*(?:false|!1|0)\b")
THREE_CLOCK_RE = re.compile(r"\bnew\s+THREE\.Clock\s*\(")
FONT_CDN_RE = re.compile(r"https?://fonts\.(?:googleapis|gstatic)\.com")
SEEK_FRAME_DEF_CODE_RE = re.compile(
    r"\b(?:(?:window|globalThis|self)\s*\.\s*)?__seekFrame\s*=|\bfunction\s+__seekFrame\b"
)
SEEK_FRAME_DEF_BRACKET_RE = re.compile(
    r"""\b(?:window|globalThis|self)\s*\[\s*['"]__seekFrame['"]\s*\]\s*="""
)
VIDEO_META_CODE_RE = re.compile(r"\b__VIDEO_META__\b")
VIDEO_META_BRACKET_RE = re.compile(
    r"""\b(?:window|globalThis|self)\s*\[\s*['"]__VIDEO_META__['"]\s*\]"""
)
GSAP_USE_RE = re.compile(r"\bgsap\b")
LAG_SMOOTHING_RE = re.compile(r"\blagSmoothing\s*\(\s*0\s*(?:,|\))")
VIRTUAL_CLOCK_RE = re.compile(r"\b__nativeRAF\b")


def _mask_non_newlines(text: str) -> str:
    return "".join("\n" if ch == "\n" else " " for ch in text)


def scan_js(text: str) -> tuple[str, str]:
    """Retorna (no_comments, code_only) preservando indices e quebras de linha."""
    n = len(text)
    no_comments = list(text)
    code_only = list(text)
    i = 0
    # Stack de profundidade de chaves para expressoes ${...} em template literals
    template_brace_stack: list[int] = []
    in_template_expr = False

    def blank(idx: int, clear_code: bool = True, clear_nc: bool = False) -> None:
        if text[idx] == "\n":
            return
        if clear_nc:
            no_comments[idx] = " "
        if clear_code:
            code_only[idx] = " "

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        # Comentario de linha //
        if ch == "/" and nxt == "/":
            while i < n and text[i] != "\n":
                blank(i, clear_code=True, clear_nc=True)
                i += 1
            continue

        # Comentario de bloco /* ... */
        if ch == "/" and nxt == "*":
            blank(i, clear_code=True, clear_nc=True)
            blank(i + 1, clear_code=True, clear_nc=True)
            i += 2
            while i < n:
                if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    blank(i, clear_code=True, clear_nc=True)
                    blank(i + 1, clear_code=True, clear_nc=True)
                    i += 2
                    break
                blank(i, clear_code=True, clear_nc=True)
                i += 1
            continue

        # String simples '...' ou dupla "..."
        if ch in ("'", '"'):
            quote = ch
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    blank(i, clear_code=True, clear_nc=False)
                    blank(i + 1, clear_code=True, clear_nc=False)
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                blank(i, clear_code=True, clear_nc=False)
                i += 1
            continue

        # Fechamento de expressao ${...} dentro de template literal
        if ch == "{" and template_brace_stack:
            template_brace_stack[-1] += 1
            i += 1
            continue

        if ch == "}" and template_brace_stack:
            template_brace_stack[-1] -= 1
            if template_brace_stack[-1] == 0:
                template_brace_stack.pop()
                i += 1
                in_template_expr = False
                # Retoma corpo do template literal
                while i < n:
                    if text[i] == "\\" and i + 1 < n:
                        blank(i, clear_code=True, clear_nc=False)
                        blank(i + 1, clear_code=True, clear_nc=False)
                        i += 2
                        continue
                    if text[i] == "$" and i + 1 < n and text[i + 1] == "{":
                        blank(i, clear_code=True, clear_nc=False)
                        blank(i + 1, clear_code=True, clear_nc=False)
                        i += 2
                        template_brace_stack.append(1)
                        in_template_expr = True
                        break
                    if text[i] == "`":
                        i += 1
                        break
                    blank(i, clear_code=True, clear_nc=False)
                    i += 1
                continue
            i += 1
            continue

        # Inicio de template literal `...`
        if ch == "`" and not in_template_expr:
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    blank(i, clear_code=True, clear_nc=False)
                    blank(i + 1, clear_code=True, clear_nc=False)
                    i += 2
                    continue
                if text[i] == "$" and i + 1 < n and text[i + 1] == "{":
                    blank(i, clear_code=True, clear_nc=False)
                    blank(i + 1, clear_code=True, clear_nc=False)
                    i += 2
                    template_brace_stack.append(1)
                    in_template_expr = True
                    break
                if text[i] == "`":
                    i += 1
                    break
                blank(i, clear_code=True, clear_nc=False)
                i += 1
            continue

        i += 1

    return "".join(no_comments), "".join(code_only)


def scan_css(text: str) -> str:
    """Remove comentarios /* ... */ em CSS preservando strings e quebras de linha."""
    n = len(text)
    out = list(text)
    i = 0
    while i < n:
        ch = text[i]
        if ch in ("'", '"'):
            quote = ch
            i += 1
            while i < n:
                if text[i] == "\\" and i + 1 < n:
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            if text[i] != "\n":
                out[i] = " "
            if text[i + 1] != "\n":
                out[i + 1] = " "
            i += 2
            while i < n:
                if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    out[i] = " "
                    out[i + 1] = " "
                    i += 2
                    break
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            continue
        i += 1
    return "".join(out)


def strip_html_comments(text: str) -> str:
    """Remove comentarios <!-- ... --> preservando indices e quebras de linha."""
    def repl(match: re.Match[str]) -> str:
        return _mask_non_newlines(match.group(0))

    return re.sub(r"<!--.*?-->", repl, text, flags=re.DOTALL)


def extract_balanced_parens(text: str, open_paren_idx: int) -> int:
    """Dado o indice de '(', retorna o indice de ')' correspondente ou len(text)."""
    depth = 0
    i = open_paren_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return n


def line_number(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def collect_files(target: Path) -> list[Path]:
    if target.is_file():
        if target.suffix.lower() in VALID_EXTS:
            return [target]
        return []
    if target.is_dir():
        files = [
            p
            for p in sorted(target.rglob("*"))
            if p.is_file()
            and p.suffix.lower() in VALID_EXTS
            and "node_modules" not in p.parts
            and ".git" not in p.parts
        ]
        return files
    return []


def _extract_html_parts(raw: str) -> tuple[str, list[tuple[int, str, str]], bool]:
    """Retorna (html_no_comments, script_blocks[(offset, no_comments, code_only)], has_gsap_src)."""
    html_clean = strip_html_comments(raw)
    has_gsap_src = False

    # Limpa comentarios CSS dentro de <style> sem alterar offsets
    style_parts = list(html_clean)
    for m in TAG_STYLE_RE.finditer(html_clean):
        s, e = m.start(1), m.end(1)
        style_parts[s:e] = list(scan_css(html_clean[s:e]))
    html_clean = "".join(style_parts)

    script_blocks: list[tuple[int, str, str]] = []
    for m in TAG_SCRIPT_RE.finditer(html_clean):
        attrs = m.group(1) or ""
        type_match = SCRIPT_TYPE_RE.search(attrs)
        if type_match:
            stype = (type_match.group(1) or type_match.group(2) or type_match.group(3) or "").strip().lower()
            if stype in NON_JS_SCRIPT_TYPES:
                continue

        src_match = SCRIPT_SRC_RE.search(attrs)
        if src_match:
            src_val = (src_match.group(1) or src_match.group(2) or src_match.group(3) or "").lower()
            if "gsap" in src_val:
                has_gsap_src = True

        body = m.group(2)
        if body:
            nc, code = scan_js(body)
            script_blocks.append((m.start(2), nc, code))

    return html_clean, script_blocks, has_gsap_src


def lint_project(files: list[Path]) -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []

    has_seek_frame = False
    has_video_meta = False
    has_gsap = False
    has_lag_smoothing = False
    has_virtual_clock = False
    has_html_or_js = False

    parsed_files: list[tuple[Path, str, str, list[tuple[int, str, str]]]] = []

    for path in files:
        ext = path.suffix.lower()
        try:
            raw = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as exc:
            errors.append(
                {
                    "code": "FILE_READ_ERROR",
                    "file": str(path),
                    "line": 0,
                    "message": f"Falha ao ler arquivo: {exc}",
                }
            )
            continue

        if ext in HTML_EXTS:
            has_html_or_js = True
            html_clean, script_blocks, has_gsap_src = _extract_html_parts(raw)
            if has_gsap_src:
                has_gsap = True
            parsed_files.append((path, ext, html_clean, script_blocks))
        elif ext in JS_EXTS:
            has_html_or_js = True
            nc, code = scan_js(raw)
            parsed_files.append((path, ext, nc, [(0, nc, code)]))
        else:
            css_clean = scan_css(raw)
            parsed_files.append((path, ext, css_clean, []))

        for _, nc, code in parsed_files[-1][3]:
            if SEEK_FRAME_DEF_CODE_RE.search(code) or SEEK_FRAME_DEF_BRACKET_RE.search(nc):
                has_seek_frame = True
            if VIDEO_META_CODE_RE.search(code) or VIDEO_META_BRACKET_RE.search(nc):
                has_video_meta = True
            if GSAP_USE_RE.search(code):
                has_gsap = True
            if LAG_SMOOTHING_RE.search(code):
                has_lag_smoothing = True
            if VIRTUAL_CLOCK_RE.search(code):
                has_virtual_clock = True

    for path, ext, full_nc, script_blocks in parsed_files:
        rel = str(path)

        # Regras de JS/TS (arquivos JS/TS ou blocos <script> em HTML)
        for base_offset, nc, code in script_blocks:
            # 1. setTimeout / setInterval
            for m in TIMER_RE.finditer(code):
                errors.append(
                    {
                        "code": "NON_DETERMINISTIC_TIMER",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": f"Uso de `{m.group(1)}()` quebra o determinismo quadro a quadro. Use timeline GSAP controlada por `t = frame / fps`.",
                    }
                )

            # 2. Date.now() / performance.now() sem shim virtual
            for m in WALL_CLOCK_RE.finditer(code):
                if m.group(1) == "performance.now" and has_virtual_clock:
                    continue
                errors.append(
                    {
                        "code": "WALL_CLOCK_DEPENDENCY",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": f"Uso de `{m.group(1)}()` depende do relogio real do sistema. Calcule tempo a partir de `frame / fps`.",
                    }
                )

            # 3. Math.random()
            for m in MATH_RANDOM_RE.finditer(code):
                errors.append(
                    {
                        "code": "UNSEEDED_RANDOM",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": "`Math.random()` gera quadros inconsistentes entre execucoes. Use PRNG com seed fixa (ex.: Mulberry32).",
                    }
                )

            # 4. repeat: -1 no GSAP (unquoted e quoted key)
            repeat_lines: set[int] = set()
            for m in REPEAT_INF_RE.finditer(code):
                ln = line_number(full_nc, base_offset + m.start())
                repeat_lines.add(ln)
                errors.append(
                    {
                        "code": "INFINITE_GSAP_REPEAT",
                        "file": rel,
                        "line": ln,
                        "message": "`repeat: -1` cria loop infinito no GSAP e pode travar seeks/duracao. Defina contagem finita compativel com a duracao.",
                    }
                )
            for m in REPEAT_INF_QUOTED_RE.finditer(nc):
                # Evita falso positivo se a chave "repeat" estiver dentro de outra string
                quote_idx = m.start()
                while quote_idx < m.end() and nc[quote_idx] not in ("'", '"'):
                    quote_idx += 1
                if quote_idx < len(code) and code[quote_idx] in ("'", '"'):
                    ln = line_number(full_nc, base_offset + quote_idx)
                    if ln not in repeat_lines:
                        errors.append(
                            {
                                "code": "INFINITE_GSAP_REPEAT",
                                "file": rel,
                                "line": ln,
                                "message": "`repeat: -1` cria loop infinito no GSAP e pode travar seeks/duracao. Defina contagem finita compativel com a duracao.",
                            }
                        )

            # 5. fetch() durante render
            for m in FETCH_RE.finditer(code):
                errors.append(
                    {
                        "code": "NETWORK_FETCH_IN_RENDER",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": "`fetch()` durante a captura torna o render dependente de rede. Embuta dados ou carregue ativos locais antes do quadro 0.",
                    }
                )

            # 6. autoAlpha/display/visibility no container .clip raiz
            for m in GSAP_CALL_RE.finditer(nc):
                open_idx = nc.find("(", m.start())
                if open_idx == -1:
                    continue
                close_idx = extract_balanced_parens(code, open_idx)
                args_code = code[m.end() : close_idx]
                if ROOT_CLIP_PROP_RE.search(args_code):
                    errors.append(
                        {
                            "code": "ROOT_CLIP_VISIBILITY",
                            "file": rel,
                            "line": line_number(full_nc, base_offset + m.start()),
                            "message": "Nao anime `autoAlpha`/`display`/`visibility` no container `.clip` raiz; anime no filho interno (ex.: `.clip > .cena-conteudo`).",
                        }
                    )

            # 7. WebGL sem preserveDrawingBuffer: true
            for m in WEBGL_CONTEXT_RE.finditer(nc):
                open_idx = nc.find("(", m.start())
                if open_idx == -1:
                    continue
                close_idx = extract_balanced_parens(code, open_idx)
                opts_code = code[m.end() : close_idx]
                if PRESERVE_FALSE_RE.search(opts_code):
                    warnings.append(
                        {
                            "code": "WEBGL_PRESERVE_BUFFER_FALSE",
                            "file": rel,
                            "line": line_number(full_nc, base_offset + m.start()),
                            "message": "Contexto WebGL com `preserveDrawingBuffer: false` pode gerar tela preta em screenshots headless. Defina `true`.",
                        }
                    )
                elif not PRESERVE_TRUE_RE.search(opts_code):
                    warnings.append(
                        {
                            "code": "WEBGL_NO_PRESERVE_BUFFER",
                            "file": rel,
                            "line": line_number(full_nc, base_offset + m.start()),
                            "message": "Contexto WebGL sem `preserveDrawingBuffer: true` pode gerar tela preta em screenshots headless.",
                        }
                    )

            # 8. THREE.Clock()
            for m in THREE_CLOCK_RE.finditer(code):
                errors.append(
                    {
                        "code": "THREE_REAL_CLOCK",
                        "file": rel,
                        "line": line_number(full_nc, base_offset + m.start()),
                        "message": "`THREE.Clock()` usa tempo real. Passe `u_time = frame / fps` diretamente no render sincrono.",
                    }
                )

        # 9. Fontes externas via CDN em HTML/CSS/JS
        for m in FONT_CDN_RE.finditer(full_nc):
            warnings.append(
                {
                    "code": "EXTERNAL_FONT_CDN",
                    "file": rel,
                    "line": line_number(full_nc, m.start()),
                    "message": "Fonte carregada via CDN externa. Prefira `@font-face` apontando para `.woff2` local para determinismo offline.",
                }
            )

    # Checagens de nivel de projeto
    if has_html_or_js:
        if not has_seek_frame:
            errors.append(
                {
                    "code": "MISSING_SEEK_FRAME",
                    "file": str(files[0]) if files else "",
                    "line": 0,
                    "message": "Contrato `window.__seekFrame(frame, fps)` nao encontrado no projeto.",
                }
            )
        if not has_video_meta:
            warnings.append(
                {
                    "code": "MISSING_VIDEO_META",
                    "file": str(files[0]) if files else "",
                    "line": 0,
                    "message": "Metadados `window.__VIDEO_META__` (width, height, fps, durationInSeconds) nao encontrados.",
                }
            )
        if has_gsap and not has_lag_smoothing:
            warnings.append(
                {
                    "code": "MISSING_LAG_SMOOTHING",
                    "file": str(files[0]) if files else "",
                    "line": 0,
                    "message": "GSAP detectado sem `gsap.ticker.lagSmoothing(0)`. Zere o lagSmoothing para impedir saltos temporais.",
                }
            )

    status = "PASS" if not errors else "CORRIGIR"
    return {
        "status": status,
        "files_checked": len(files),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def _emit_fatal(message: str, use_json: bool) -> int:
    if use_json:
        payload = {
            "status": "ERRO",
            "error": message,
            "files_checked": 0,
            "error_count": 0,
            "warning_count": 0,
            "errors": [],
            "warnings": [],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"Erro: {message}", file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Valida determinismo e contrato de render de composicoes de video por codigo."
    )
    parser.add_argument("target", help="Arquivo ou diretorio da composicao (HTML/CSS/JS/TS)")
    parser.add_argument("--json", action="store_true", help="Emite relatorio estruturado em JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Retorna codigo de saida 1 tambem quando houver warnings",
    )
    args = parser.parse_args()

    target = Path(args.target)
    try:
        exists = target.exists()
    except OSError as exc:
        return _emit_fatal(f"falha ao acessar caminho: {target} ({exc})", args.json)

    if not exists:
        return _emit_fatal(f"caminho nao encontrado: {target}", args.json)

    try:
        files = collect_files(target)
    except OSError as exc:
        return _emit_fatal(f"falha ao listar arquivos em: {target} ({exc})", args.json)

    if not files:
        if target.is_file():
            return _emit_fatal(
                f"extensao nao suportada (use HTML/CSS/JS/TS): {target}", args.json
            )
        return _emit_fatal(
            f"nenhum arquivo HTML/CSS/JS/TS encontrado em: {target}", args.json
        )

    result = lint_project(files)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"Gate Etapa 3: {result['status']} | arquivos={result['files_checked']} | "
            f"erros={result['error_count']} | warnings={result['warning_count']}"
        )
        for item in result["errors"]:
            loc = f"{item['file']}:{item['line']}" if item["line"] else item["file"]
            print(f"[ERRO] {item['code']} ({loc}): {item['message']}")
        for item in result["warnings"]:
            loc = f"{item['file']}:{item['line']}" if item["line"] else item["file"]
            print(f"[AVISO] {item['code']} ({loc}): {item['message']}")

    if result["error_count"] > 0:
        return 1
    if args.strict and result["warning_count"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
