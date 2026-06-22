# -*- coding: utf-8 -*-
"""
Reconstrói o livro a partir do PDF: cruza páginas, remove notas de rodapé,
aplica SSML (anos, fonética conceptual, quebras) e gera
LIVRO_RECONSTRUIDO_SSML.txt (sem chamar a API de áudio).
"""
from __future__ import annotations

import argparse
import html
import re
import statistics
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import fitz

from process_pdf import clean_hyphenation, reconstruct_paragraphs

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "LIVRO_RECONSTRUIDO_SSML.txt"
DEFAULT_PDF = ROOT / "source" / "Livro.pdf"

# Mesmos títulos / rodapés do process_pdf (linhas a ignorar ao cruzar páginas)
SKIP_PHRASES = {
    "LINGUAGEM E COGNIÇÃO",
    "LINGUAGEM E",
    "COGNIÇÃO",
    "DIVERSIDADES, PERCEPÇÕES, ACESSOS E INTEGRAÇÃO",
    "DIVERSIDADES, PERCEPÇÕES,",
    "ACESSOS E INTEGRAÇÃO",
    "UNIVERSIDADE DE SÃO PAULO",
    "INSTITUTO DE ESTUDOS AVANÇADOS",
    "SEÇÃO 1",
    "SEÇÃO 2",
    "SEÇÃO 3",
    "SEÇÃO 4",
    "ENTRE VOZES E OLHARES: NARRATIVAS DE ABERTURA",
    "ENTRE VOZES, E OLHARES: NARRATIVAS DE ABERTURA",
    "CAMINHOS DA INCLUSÃO: DIÁLOGOS COM INSTITUIÇÕES PARCEIRAS",
    "CAMINHOS DA INCLUSÃO: DIÁLOGOS COM",
    "INSTITUIÇÕES PARCEIRAS",
    "PERSPECTIVAS E INTERSECÇÕES:",
    "DIÁLOGOS SOBRE COGNIÇÃO, LINGUAGEM E INCLUSÃO",
    "INTERFACES DO SABER: LINGUAGEM, COGNIÇÃO E CULTURA EM DEBATE",
}

# Regex: anos com 4 dígitos (contexto livro; evita 0000-0999 muito fora)
_PATTERN_YEAR = re.compile(
    r"\b((?:1[0-9]{3}|20[0-9]{2}))\b"
)

# Variações de "conceptual" / "conceitual" (IPA + mapa)
_CONCEPT_RE = re.compile(r"(?i)(con(cep|cei)tual\w*)\b")
_CONCEPT_BASE_IPA = "kõseptuˈal"
# Mapa de palavras conhecidas (minúsculas) -> IPA
_CONCEPT_EXACT: dict[str, str] = {
    "conceptualização": "kõseptualizɐˈsɐ̃w",
    "conceptualizacao": "kõseptualizɐˈsɐ̃w",
    "conceptualizações": "kõseptualizɐˈsɐ̃j̃s",
    "conceptualizacoes": "kõseptualizɐˈsɐ̃j̃s",
    "conceptuais": "kõseptuˈajs",
    "conceptual": "kõseptuˈal",
    "conceptualidade": "kõseptualidˈadʒi",
    "conceptualismos": "kõseptʃualiˈzmuʃ",
    "conceptualismo": "kõseptualízmʊ",
    "conceptuando": "kõseptuˈɐ̃dʊ",
    "conceptuada": "kõseptuˈadɐ",
    "conceptuado": "kõseptuˈadʊ",
    "conceptuadas": "kõseptuˈadɐʃ",
    "conceptuados": "kõseptuˈadʊʃ",
    "conceptualmente": "kõseptuˈaʊmẽtʃi",
    "conceitualmente": "kõsɛj̃twˈaʊmẽtʃi",
    "conceituais": "kõsɛj̃tˈwaʲʃ",
    "conceitual": "kõsɛj̃tˈwal",
}


def is_header_footer_or_pagenum(block_text, y0, y1, page_height):
    stripped = block_text.strip()
    if stripped.isdigit():
        return True
    if y1 < (page_height * 0.10) or y0 > (page_height * 0.90):
        if len(stripped) < 70:
            return True
    return False


def is_footnote_block(y0, page_height: float, text: str) -> bool:
    """Nota de rodapé: bloco no terço inferior e linha(s) 'N. texto'."""
    if y0 < page_height * 0.64:
        return False
    first = text.strip().split("\n", 1)[0].strip() if text.strip() else ""
    return bool(re.match(r"^\d{1,2}\.\s+\S", first))


def strip_trailing_footnote_paras(page_text: str) -> str:
    """Remove parágrafo(s) finais se só tiverem linhas 'N. ...' (comum em notas de rodapé)."""
    out = page_text.rstrip()
    if not out:
        return out
    parts = re.split(r"\n\s*\n+", out)
    while parts:
        last = parts[-1].strip()
        if not last:
            parts.pop()
            continue
        lines = [ln for ln in last.split("\n") if ln.strip()]
        if not lines:
            parts.pop()
            continue
        if all(re.match(r"^\d{1,2}\.\s+\S", ln.strip()) for ln in lines):
            parts.pop()
        else:
            break
    return "\n\n".join(parts) if parts else out


def extract_single_page(
    page: fitz.Page,
    page_height: float,
) -> str:
    blocks = page.get_text("blocks")
    x0_list = [
        b[0]
        for b in blocks
        if b[6] == 0
        and b[4].strip()
        and not is_header_footer_or_pagenum(b[4], b[1], b[3], page_height)
    ]
    median_x0 = statistics.median(x0_list) if x0_list else 70.0
    thr = median_x0 + 25.0
    buf: list[str] = []
    skip_titles = {k.upper() for k in SKIP_PHRASES}
    for b in blocks:
        x0, y0, _x1, y1, text, _block_no, btype = b
        if btype == 1:
            continue
        if is_header_footer_or_pagenum(text, y0, y1, page_height):
            continue
        if is_footnote_block(y0, page_height, text):
            continue
        text = clean_hyphenation(text)
        if x0 > thr and len(text.strip()) > 50:
            if text.strip()[-1] in ".!?:;":
                text = f'"{text.strip()}"'
        for line in text.split("\n"):
            s = line.strip()
            if not s:
                continue
            if s.replace(" ", "").isdigit():
                continue
            if s.upper() in skip_titles:
                continue
            buf.append(s)
    raw = "\n".join(buf)
    return strip_trailing_footnote_paras(raw)


# Aspas, parêntesis e pós-pontuação a ignorar ao detetar fim de frase (sem espaço)
_TRAIL_AFTER_SENTENCE = frozenset(
    ["'", '"', ")", "]", "}", ">", "»", "«", "\u201c", "\u201d", "\u2018", "\u2019"]
)


def ends_with_strong_punct(s: str) -> bool:
    t = s.rstrip()
    if not t:
        return False
    while t and t[-1] in _TRAIL_AFTER_SENTENCE:
        t = t[:-1].rstrip()
    if not t:
        return False
    return t[-1] in ".!?"


def strip_leading_header_content(text: str) -> str:
    """Cabeçalho / número de página / frases do miolo repetidas no início de página."""
    lines = text.split("\n")
    out: list[str] = []
    skip_mode = True
    for line in lines:
        s = line.strip()
        if not s and not out:
            continue
        u = s.upper()
        if (
            skip_mode
            and s.replace(" ", "").isdigit()
            and len(s) <= 4
        ):
            continue
        if skip_mode and u in {k.upper() for k in SKIP_PHRASES}:
            continue
        if (
            skip_mode
            and len(s) < 50
            and s.isupper()
            and s.isalpha()
        ):
            continue
        skip_mode = False
        out.append(s)
    return "\n".join(out) if out else text.strip()


def merge_pages_corpus(pages: list[str]) -> str:
    """
    Se o texto da página N não fechar com . ? !, junta a página N+1
    (após retirar cabeçalho do começo) numa sequência contínua.
    """
    if not pages:
        return ""
    acc = strip_leading_header_content(pages[0].strip())
    for p in pages[1:]:
        p = p.strip()
        if not p:
            continue
        p = strip_leading_header_content(p)
        if not p:
            continue
        if not acc:
            acc = p
            continue
        if not ends_with_strong_punct(acc):
            acc = acc.rstrip() + " " + p
        else:
            acc = acc + "\n\n" + p
    return acc


# Números de nota colados a palavra: sentido1 -> sentido (1–2 algarismos, não vira parte de nº maiores)
_PATTERN_STICKY_NOTE = re.compile(
    r"([a-zA-ZÀ-ÿáéíóúâêôãõçÁÉ]{4,})([0-9]{1,2})(?![0-9])"
    r"(?=[\s,.:;!\?\-…\)\]»\"'’\-]|$)"
)


def clean_sticky_note_numbers(text: str) -> str:
    return _PATTERN_STICKY_NOTE.sub(r"\1", text)


def collapse_inline_newlines(text: str) -> str:
    t = re.sub(r"[ \t\r\f\v]+", " ", text)
    t = re.sub(r" *\n+ *", " ", t)
    return t.strip()


def apply_years_say_as(text: str) -> str:
    def rep(m: re.Match) -> str:
        y = m.group(1)
        return (
            f'<say-as interpret-as="date" format="yyyy">{escape(y)}</say-as>'
        )

    return _PATTERN_YEAR.sub(rep, text)


def conceptual_phoneme_for_word(word: str) -> str:
    low = word.lower()
    if low in _CONCEPT_EXACT:
        ph = _CONCEPT_EXACT[low]
    elif low.startswith("conceptualiz"):
        ph = "kõseptualizɐˈsɐ̃w"
    elif "conceptual" in low and low.endswith("is"):
        ph = "kõseptuˈajs"
    else:
        ph = _CONCEPT_BASE_IPA
    inner = escape(word)
    ph_attr = ph.replace("&", "&amp;").replace('"', "&quot;")
    return (
        f'<phoneme alphabet="ipa" ph="{ph_attr}">{inner}</phoneme>'
    )


def apply_conceptual_phonemes(text: str) -> str:
    return _CONCEPT_RE.sub(
        lambda m: conceptual_phoneme_for_word(m.group(0)),
        text,
    )


def is_probably_title(para: str) -> bool:
    p = para.strip()
    if not p or "\n" in p:
        return False
    if len(p) > 200:
        return False
    if p.endswith(":") and len(p.split()) <= 20:
        return True
    if p.isupper() and len(p) < 100 and p.isprintable():
        return True
    return False


def build_ssml_body(paragraphs: list[str]) -> str:
    """Um <p> por parágrafo; pausas: 1s após títulos, 600ms entre o resto."""
    segs: list[str] = []
    prev_was_title = False
    for i, raw in enumerate(paragraphs):
        raw = raw.strip()
        if not raw:
            continue
        p_xml = f"<p>{raw}</p>"
        plain_for_title = re.sub(r"<[^>]+>", "", raw)
        plain_for_title = html.unescape(plain_for_title)
        is_title = is_probably_title(plain_for_title)
        if not segs:
            segs.append(p_xml)
        else:
            if prev_was_title:
                segs.append(f'<break time="1s"/>')
            else:
                segs.append(f'<break time="600ms"/>')
            segs.append(p_xml)
        prev_was_title = is_title
    return "\n".join(segs)


def build_full_ssml(body: str) -> str:
    return f"<speak>\n{body}\n</speak>\n"


def run_pipeline(merged_reconstructed: str) -> str:
    # Parágrafos lógicos (duplos newline do reconstruct_paragraphs)
    blocks = [b.strip() for b in re.split(r"\n\n+", merged_reconstructed) if b.strip()]
    out_paras: list[str] = []
    for b in blocks:
        flat = collapse_inline_newlines(b)
        if not flat:
            continue
        step = clean_sticky_note_numbers(flat)
        step = escape(step)
        step = apply_years_say_as(step)
        step = apply_conceptual_phonemes(step)
        out_paras.append(step)
    body = build_ssml_body(out_paras)
    return build_full_ssml(body)


def extract_pages_from_pdf(
    pdf_path: Path,
    start: int = 0,
    end: int | None = None,
) -> list[str]:
    doc = fitz.open(pdf_path)
    n = len(doc)
    e = n if end is None else min(end, n)
    pages: list[str] = []
    for idx in range(max(0, start), e):
        p = doc[idx]
        h = p.rect.height
        pt = extract_single_page(p, h)
        if pt:
            pages.append(pt)
    doc.close()
    return pages


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Gera LIVRO_RECONSTRUIDO_SSML.txt (sem TTS).",
    )
    ap.add_argument(
        "--pdf",
        type=Path,
        default=DEFAULT_PDF,
        help="Caminho do PDF (padrão: Livro.pdf na pasta do projeto).",
    )
    ap.add_argument(
        "--start-page",
        type=int,
        default=0,
        help="Página inicial (0-based, índice PyMuPDF).",
    )
    ap.add_argument(
        "--end-page",
        type=int,
        default=None,
        help="Página final exclusiva (padrão: até o fim do PDF).",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=OUT_FILE,
        help=f"Ficheiro de saída (padrão: {OUT_FILE.name}).",
    )
    args = ap.parse_args()
    pdf = args.pdf
    if not pdf.is_file():
        print(f"PDF não encontrado: {pdf}", file=sys.stderr)
        sys.exit(1)

    pages = extract_pages_from_pdf(
        pdf, start=args.start_page, end=args.end_page
    )
    if not pages:
        print("Nenhum texto extraído do PDF.", file=sys.stderr)
        sys.exit(1)

    merged = merge_pages_corpus(pages)
    # Mesma lógica de recompor parágrafos e continuidade (process_pdf)
    rec = reconstruct_paragraphs(merged)
    final_ssml = run_pipeline(rec)

    args.out.write_text(final_ssml, encoding="utf-8")
    print(f"Escrito: {args.out} ({args.out.stat().st_size} bytes).")


if __name__ == "__main__":
    main()
