import sys
import re

for filename in ['Capitulo_01_Secao_1_TTS.txt', 'Capitulo_02_Secao_2_TTS.txt', 'Capitulo_03_Secao_3_TTS.txt', 'Capitulo_04_Secao_4_TTS.txt']:
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if 'Linc' in line:
                    print(f"{filename}[{i+1}]: {line.strip()}")
    except FileNotFoundError:
        pass
