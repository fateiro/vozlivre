# -*- coding: utf-8 -*-
"""Gera um áudio de teste com variações de pronúncia de 'conceptuais'."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CREDS = ROOT / "audiobook-494618-b2c3e0fb1afc.json"
os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", str(CREDS))

TENTATIVAS = [
    # cada item: numero, texto enviado ao TTS
    # formato: "número X. palavra. frase com contexto."
    ("1",  "ghosting"),
    ("2",  "eye-tracking"),
    ("3",  "storytelling"),
    ("4",  "feedback"),
    ("5",  "online"),
    ("6",  "design"),
    ("7",  "layout"),
    ("8",  "meme"),
    ("9",  "bullying"),
    ("10", "fake news"),
    ("11", "flashmob"),
    ("12", "download"),
    ("13", "software"),
    ("14", "framework"),
    ("15", "insight"),
    ("16", "overview"),
    ("17", "scanner"),
    ("18", "login"),
]

def main():
    from google.cloud import texttospeech
    client = texttospeech.TextToSpeechClient()
    voice = texttospeech.VoiceSelectionParams(
        language_code="pt-BR", name="pt-BR-Neural2-B"
    )
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate=0.85,
    )

    partes = []
    for num, tentativa in TENTATIVAS:
        texto = f"Número {num}. {tentativa}. {tentativa}."
        print(f"  {num:>2}. {tentativa}")
        resp = client.synthesize_speech(
            input=texttospeech.SynthesisInput(text=texto),
            voice=voice,
            audio_config=audio_config,
        )
        partes.append(resp.audio_content)

    out = ROOT / "audio_gerado" / "teste_conceptuais.mp3"
    out.write_bytes(b"".join(partes))
    print(f"\nSalvo em: {out}")

if __name__ == "__main__":
    main()
