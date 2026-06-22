# -*- coding: utf-8 -*-
"""
Gera o PRÓXIMO capítulo ainda sem MP3, um por vez.
Uso: python generate_next.py

Aplica automaticamente todas as correções fonéticas antes de enviar ao TTS,
mesmo que o arquivo _TTS_Processado.txt tenha sido gerado com código antigo.
"""
import os
import re
import sys
from pathlib import Path
from process_pdf import ARTICLES_MAP
from phonetics import apply_phonetics

# Força UTF-8 no terminal Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "audio_gerado"


def _anchor_to_name(anchor: str) -> str:
    """Converte âncora do sumário em nome de arquivo seguro."""
    name = re.sub(r"[:\\/*?\"<>|]", "-", anchor)
    name = re.sub(r"\s+", "_", name.strip())
    return name[:80]


# Detecta onde o corpo do texto começa dentro do bloco de cabeçalho.
# Infinitivos e artigos seguidos de palavra minúscula longa indicam
# início de frase de corpo, não nome/cargo de autor.
_BODY_STARTER = re.compile(
    r"(?<=\S) +"
    r"(?="
    r"(?:Ser|Estar|Ter|Poder|Dever|Fazer|Saber|Querer|Precisar) [a-záéíóúâêîôûãõàèìòùç]"
    r"|[AO]s? [a-záéíóúâêîôûãõàèìòùç]{4}"    # "A acessibilidade", "Os dados"
    r"|Um[a]? [a-záéíóúâêîôûãõàèìòùç]{4}"     # "Uma proposta", "Um estudo"
    r"|[a-záéíóúâêîôûãõàèìòùç]{8}"             # palavra minúscula longa (≥8) após nome próprio
    r")"
)


def _ensure_period(text: str) -> str:
    t = text.rstrip()
    return t if t.endswith((".", "!", "?")) else t + "."


def add_pauses(content: str, anchor: str) -> str:
    """
    Separa título, autores e corpo do texto com ponto + linha dupla,
    forçando o TTS a pausar entre cada seção.

    Caso o bloco de cabeçalho contenha a primeira frase do corpo
    colada ao fim (sem \n\n), detecta o ponto de corte via _BODY_STARTER
    e move essa frase para o início do corpo.
    """
    parts = content.split("\n\n", 1)
    header = parts[0].strip()
    body = parts[1].strip() if len(parts) > 1 else ""

    title_phon = apply_phonetics(anchor)
    extra_body = ""

    if header.lower().startswith(title_phon.lower()):
        title_text = header[: len(title_phon)]
        author_text = header[len(title_phon) :].strip()

        # Se author_text começa com minúscula, é corpo colado ao título (sem autor)
        if author_text and author_text[0].islower():
            extra_body = author_text
            author_text = ""
        # Se o "bloco de autor" for longo, verifica se o corpo foi colado nele
        elif len(author_text) > 50:
            m = _BODY_STARTER.search(author_text, 30)
            if m:
                extra_body = author_text[m.end() :].strip()
                author_text = author_text[: m.start()].strip()

        if author_text:
            header = f"{_ensure_period(title_text)}\n\n{_ensure_period(author_text)}"
        else:
            header = _ensure_period(title_text)
    else:
        header = _ensure_period(header)

    body_parts = [p for p in [extra_body, body] if p]
    full_body = "\n\n".join(body_parts)
    return header + "\n\n" + full_body if full_body else header


SECTION_TITLES = {
    # filename do primeiro artigo da seção -> (texto do título, nome do mp3)
    "Secao_1_Artigo_01": (
        "1 entre vozes e olhares: narrativas de abertura",
        "00_Secao_1_Titulo_Entre_Vozes_e_Olhares",
    ),
    "Secao_2_Artigo_01": (
        "2 caminhos da inclusão: diálogos com instituições parceiras",
        "00_Secao_2_Titulo_Caminhos_da_Inclusao",
    ),
    "Secao_3_Artigo_01": (
        "3 perspectivas e intersecções: diálogos sobre cognição, linguagem e inclusão",
        "00_Secao_3_Titulo_Perspectivas_e_Interseccoes",
    ),
    "Secao_4_Artigo_01": (
        "4 interfaces do saber: linguagem, cognição e cultura em debate",
        "00_Secao_4_Titulo_Interfaces_do_Saber",
    ),
}


def _build_queue() -> list[dict]:
    """
    Retorna lista ordenada de capítulos na ordem do ARTICLES_MAP,
    incluindo títulos de seção e Parte1/Parte2 quando existirem.
    Cada entrada: {txt, mp3, label}
    """
    queue = []
    seen = set()

    entries = [
        {"anchor": "Apresentação Geral",    "filename": "00_Apresentacao_Geral"},
        *ARTICLES_MAP,
        {"anchor": "Sobre os Autores",      "filename": "99_Sobre_os_Autores"},
    ]

    for item in entries:
        base = item["filename"]
        anchor = item["anchor"]
        if base in seen:
            continue
        seen.add(base)

        # Injeta título de seção antes do primeiro artigo de cada seção
        sec_key = "_".join(base.split("_")[:4])  # e.g. "Secao_1_Artigo_01"
        if sec_key in SECTION_TITLES:
            texto, mp3_stem = SECTION_TITLES[sec_key]
            mp3 = OUT_DIR / f"{mp3_stem}.mp3"
            queue.append({"txt": None, "mp3": mp3, "label": anchor[:0] + texto.title(), "anchor": texto, "titulo_texto": texto})

        # Verifica se existem versões Parte1/Parte2
        parts = sorted((ROOT / "texts").glob(f"{base}_Parte*_TTS_Processado.txt"))
        single = ROOT / "texts" / f"{base}_TTS_Processado.txt"

        if parts:
            for p in parts:
                suffix = re.search(r"(Parte\d+)", p.name)
                suffix_str = f" — {suffix.group(1)}" if suffix else ""
                label = f"{anchor}{suffix_str}"
                stem = re.sub(r"_TTS_Processado\.txt$", "", p.name)
                mp3 = OUT_DIR / f"{stem}.mp3"
                queue.append({"txt": p, "mp3": mp3, "label": label, "anchor": anchor})
        elif single.exists():
            stem = re.sub(r"_TTS_Processado\.txt$", "", single.name)
            mp3 = OUT_DIR / f"{stem}.mp3"
            queue.append({"txt": single, "mp3": mp3, "label": anchor, "anchor": anchor})

    return queue


def main():
    OUT_DIR.mkdir(exist_ok=True)

    creds = ROOT / "credentials" / "audiobook-494618-b2c3e0fb1afc.json"
    if creds.exists():
        os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", str(creds))

    from google.cloud import texttospeech
    from gcp_tts_audiobook import pick_voice, text_to_mp3

    queue = _build_queue()
    if not queue:
        print("Nenhum arquivo _TTS_Processado.txt encontrado. Rode o pipeline de extração primeiro.")
        sys.exit(1)

    done = [e for e in queue if e["mp3"].exists()]
    pending = [e for e in queue if not e["mp3"].exists()]

    if not pending:
        print(f"Todos os {len(queue)} capítulos já foram gerados em {OUT_DIR}")
        sys.exit(0)

    entry = pending[0]
    txt_path = entry["txt"]  # None para títulos de seção
    mp3_path: Path = entry["mp3"]
    label: str = entry["label"]

    width = 60
    print(f"\n{'-' * width}")
    print(f"  Capitulo : {label}")
    print(f"  Fonte    : {txt_path.name if txt_path else '(titulo de secao)'}")
    print(f"  Saida    : {mp3_path}")
    print(f"  Progresso: {len(done)}/{len(queue)} gerados, {len(pending) - 1} restantes apos este")
    print(f"{'-' * width}\n")

    client = texttospeech.TextToSpeechClient()
    voice = pick_voice(client, texttospeech)
    print(f"Voz: {voice.name}")

    # Entrada de título de seção (sem TXT — gera direto do texto)
    if txt_path is None:
        content = entry["titulo_texto"]
    else:
        content = txt_path.read_text(encoding="utf-8")
        if not content.strip():
            print("Arquivo vazio — pulando.")
            mp3_path.write_bytes(b"")
            sys.exit(0)
        content = apply_phonetics(content)
        content = add_pauses(content, entry["anchor"])

    audio = text_to_mp3(client, texttospeech, content, voice, speaking_rate=1.0)
    mp3_path.write_bytes(audio)

    size_kb = len(audio) // 1024
    print(f"\nConcluido! {size_kb} KB -> {mp3_path.name}")

    if len(pending) > 1:
        next_label = pending[1]["label"]
        print(f"Proximo   : {next_label}")
        print(f"\nQuando estiver pronto, rode novamente:  python generate_next.py")
    else:
        print("\nEste era o ultimo capitulo. Audiobook completo!")


if __name__ == "__main__":
    main()
