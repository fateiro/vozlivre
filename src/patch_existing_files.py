# -*- coding: utf-8 -*-
"""
Aplica as correções fonéticas novas aos arquivos *_TTS_Processado.txt já gerados,
sem precisar reprocessar o PDF original.

Seguro re-aplicar: as substituições são idempotentes (o replacement nunca contém
o original como substring com word boundaries).

Novidades incluídas neste patch:
  - oftalmologia → oftalmo logia
  - concordância de gênero nos centenas (6800 consultas → seis mil e oitocentas)
  - et al. → e tal
  - siglas: ASHA, AFI, AVC, TDL, CVCV, fMRI, PET-FDG, PET, MEG, MRI, COCA, TIMC, WPA, FAETEC
  - URLs (https: barra barra ...) → (disponível online)
"""
import re
import glob
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, os.path.dirname(__file__))
from phonetics import apply_phonetics
from process_tts import _remove_urls


def patch_file(path: str) -> bool:
    with open(path, 'r', encoding='utf-8') as f:
        original = f.read()

    text = apply_phonetics(original)
    text = _remove_urls(text)

    if text == original:
        print(f"  sem alterações: {os.path.basename(path)}")
        return False

    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"  atualizado:     {os.path.basename(path)}")
    return True


if __name__ == "__main__":
    files = sorted(glob.glob(str(ROOT / "texts" / "*_TTS_Processado.txt")))
    if not files:
        print("Nenhum arquivo *_TTS_Processado.txt encontrado.")
        sys.exit(1)

    changed = 0
    for f in files:
        if patch_file(f):
            changed += 1

    print(f"\nPatch concluído: {changed}/{len(files)} arquivos atualizados.")
