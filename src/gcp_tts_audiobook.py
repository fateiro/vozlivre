# -*- coding: utf-8 -*-
"""
Gera arquivos de áudio (MP3) a partir de *_TTS_Processado.txt com Google Cloud Text-to-Speech.
Usa a chave de serviço JSON na pasta do projeto (GOOGLE_APPLICATION_CREDENTIALS).
"""
import argparse
import glob
import os
import re
import sys
from pathlib import Path

# Diretório do projeto
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_KEY = ROOT / "credentials" / "audiobook-494618-b2c3e0fb1afc.json"

# API: entrada até 5000 bytes UTF-8. Dividir por ~4500 caracteres e garantir bytes <= 5000.
MAX_API_BYTES = 5000
MAX_CHUNK_CHARS = 4500

# Vozes pt-BR (alta qualidade: Neural2 primeiro, depois Wavenet)
VOICE_CANDIDATES = [
    ("pt-BR", "pt-BR-Neural2-B"),
    ("pt-BR", "pt-BR-Neural2-C"),
    ("pt-BR", "pt-BR-Neural2-A"),
    ("pt-BR", "pt-BR-Neural2-D"),
    ("pt-BR", "pt-BR-Wavenet-B"),
    ("pt-BR", "pt-BR-Wavenet-C"),
    ("pt-BR", "pt-BR-Standard-A"),
]


def _set_credentials() -> None:
    key = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not key and DEFAULT_KEY.is_file():
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(DEFAULT_KEY)
    if not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
        print(
            "Defina GOOGLE_APPLICATION_CREDENTIALS para o .json da service account, "
            f"ou coloque o ficheiro em: {DEFAULT_KEY}",
            file=sys.stderr,
        )
        sys.exit(1)


def _utf8_len_bytes(s: str) -> int:
    return len(s.encode("utf-8"))


def _max_substring_fitting_bytes(text: str, start: int, max_bytes: int) -> str:
    """Maior text[start:??] cujo UTF-8 tem <= max_bytes."""
    if start >= len(text):
        return ""
    lo, hi = start + 1, len(text)
    best = start
    while lo <= hi:
        mid = (lo + hi) // 2
        chunk = text[start:mid]
        if _utf8_len_bytes(chunk) <= max_bytes:
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return text[start:best] if best > start else ""


def split_text_to_chunks(
    text: str,
    max_chars: int = MAX_CHUNK_CHARS,
    max_bytes: int = MAX_API_BYTES,
) -> list[str]:
    """
    Se o texto for maior que `max_chars` (4500) ou exceder `max_bytes` (5000) em UTF-8,
    divide em partes, preferindo quebras em parágrafo frase. Cada parte respeita o teto
    de 5000 bytes; blocos têm no máximo `max_chars` caracteres, a menos que bytes forcem
    corte mais curto.
    """
    text = text.strip()
    if not text:
        return []
    n = len(text)
    if n <= max_chars and _utf8_len_bytes(text) <= max_bytes:
        return [text]

    chunks: list[str] = []
    i = 0
    while i < n:
        j = min(i + max_chars, n)
        if _utf8_len_bytes(text[i:j]) > max_bytes:
            seg = _max_substring_fitting_bytes(text, i, max_bytes)
            if not seg:
                raise ValueError(
                    "Texto com segmento inválido para a API (limite de 5000 bytes UTF-8)."
                )
            j = i + len(seg)
        elif j < n:
            window = text[i:j]
            best_end = j
            min_rel = max(40, len(window) // 6)
            for br in ("\n\n", "\n", ". ", "! ", "? ", "; "):
                rel = window.rfind(br)
                if rel <= min_rel:
                    continue
                cand = i + rel + len(br)
                if (
                    cand > i
                    and cand <= i + max_chars
                    and _utf8_len_bytes(text[i:cand]) <= max_bytes
                ):
                    best_end = cand
                    break
            j = best_end
        seg = text[i:j]
        if not seg:
            j = min(i + 1, n)
            seg = text[i:j]
        chunks.append(seg)
        if j <= i:
            j = i + 1
        i = j
    return [c for c in chunks if c.strip()]


def pick_voice(client, texttospeech):
    try:
        req = texttospeech.ListVoicesRequest(language_code="pt-BR")
        available = [v.name for v in client.list_voices(request=req).voices]
    except Exception:
        available = []
    if available:
        avset = set(available)
        for lang, name in VOICE_CANDIDATES:
            if name in avset:
                return texttospeech.VoiceSelectionParams(language_code=lang, name=name)
        for name in available:
            if name.startswith("pt-BR-"):
                return texttospeech.VoiceSelectionParams(
                    language_code="pt-BR", name=name
                )
    return texttospeech.VoiceSelectionParams(
        language_code="pt-BR", name=VOICE_CANDIDATES[0][1]
    )


def synthesize_chunk(client, texttospeech, text: str, voice, speaking_rate: float) -> bytes:
    input_ = texttospeech.SynthesisInput(text=text)
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate=speaking_rate,
    )
    return client.synthesize_speech(
        input=input_, voice=voice, audio_config=audio_config
    ).audio_content


def text_to_mp3(
    client,
    texttospeech,
    text: str,
    voice,
    speaking_rate: float,
) -> bytes:
    parts = split_text_to_chunks(text)
    if not parts:
        return b""
    out = bytearray()
    for p in parts:
        out += synthesize_chunk(client, texttospeech, p, voice, speaking_rate)
    return bytes(out)


def safe_stem(name: str) -> str:
    s = re.sub(r"_TTS_Processado\.txt$", "", name, flags=re.I)
    return re.sub(r"[^\w\-]+", "_", s, flags=re.UNICODE)[:200]


def main() -> None:
    _set_credentials()

    parser = argparse.ArgumentParser(
        description="Gera MP3 a partir de ficheiros *_TTS_Processado.txt (Google Cloud TTS)"
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=ROOT / "audio_gerado",
        help="Pasta de saída (default: audio_gerado no projeto)",
    )
    parser.add_argument(
        "--max-files",
        type=int,
        default=0,
        help="Só processa os N primeiros ficheiros (0 = todos)",
    )
    parser.add_argument(
        "--speaking-rate",
        type=float,
        default=1.0,
        help="Velocidade (0.25–4.0, default 1.0)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenera mesmo se o MP3 já existir",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        help="Processar só este ficheiro (nome na raiz do projeto ou caminho completo).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Mostra contagem de partes e, por parte, caracteres e bytes UTF-8.",
    )
    args = parser.parse_args()

    from google.cloud import texttospeech

    client = texttospeech.TextToSpeechClient()
    voice = pick_voice(client, texttospeech)

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.file:
        candidate = Path(args.file)
        if not candidate.is_file():
            candidate = ROOT / "texts" / args.file
        if not candidate.is_file():
            candidate = ROOT / args.file
        if not candidate.is_file():
            print(
                f"Ficheiro não encontrado: {args.file}",
                file=sys.stderr,
            )
            sys.exit(1)
        files = [str(candidate.resolve())]
    else:
        pattern = str(ROOT / "texts" / "*_TTS_Processado.txt")
        files = sorted(glob.glob(pattern))
        if args.max_files and args.max_files > 0:
            files = files[: args.max_files]

    if not files:
        print("Nenhum ficheiro *_TTS_Processado.txt encontrado.", file=sys.stderr)
        sys.exit(1)

    print(f"Usando voz: {voice.name!r} | saída: {out_dir}")

    for i, fpath in enumerate(files, 1):
        p = Path(fpath)
        stem = safe_stem(p.name) or f"parte_{i:03d}"
        dest = out_dir / f"{stem}.mp3"
        if dest.is_file() and not args.force:
            print(f"[{i}/{len(files)}] Saltar (já existe): {dest.name}")
            continue
        with open(p, "r", encoding="utf-8") as f:
            content = f.read()
        if not content.strip():
            print(f"[{i}/{len(files)}] Vazio: {p.name}")
            continue
        if args.verbose:
            parts = split_text_to_chunks(content)
            print(
                f"  Partes: {len(parts)} (máx. {MAX_CHUNK_CHARS} chars, {MAX_API_BYTES} bytes/parte)"
            )
            for k, seg in enumerate(parts, 1):
                nb = _utf8_len_bytes(seg)
                print(f"    {k}: {len(seg)} chars, {nb} bytes UTF-8")
        try:
            audio = text_to_mp3(
                client, texttospeech, content, voice, args.speaking_rate
            )
        except Exception as e:
            print(f"[{i}/{len(files)}] ERRO {p.name}: {e}", file=sys.stderr)
            continue
        dest.write_bytes(audio)
        print(f"[{i}/{len(files)}] OK {dest.name} ({len(audio)} bytes)")

    print("Concluído.")


if __name__ == "__main__":
    main()
