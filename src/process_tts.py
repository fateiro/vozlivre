import re
import sys
import glob
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Token URL: palavra, dígito, ponto, hífen, %, /, colchetes – tudo que aparece em URLs
_URL_TOKEN = r'[\w.\-/%\[\]]+'

def _remove_urls(text: str) -> str:
    """Remove URLs de textos TTS, cobrindo formatos originais e pós-conversão de '/'→'barra'."""
    # 1. Limpa resíduo de passe anterior: (disponível online) seguido de lixo de URL
    text = re.sub(
        r'\(disponível online\)' + r'(?:' + _URL_TOKEN + r'|\s+barra\s+|\s+' + _URL_TOKEN + r')*',
        '(disponível online)', text
    )
    # 2. https:// ou https: barra [barra] ... (forma original e pós-barra)
    text = re.sub(
        r'https?:\s*(?://|(?:barra\s*)+/?)\s*'
        + _URL_TOKEN + r'(?:(?:\s+barra\s+|\s*/\s*)' + _URL_TOKEN + r')*',
        '(disponível online)', text, flags=re.IGNORECASE
    )
    # 3. www. seguido de barras
    text = re.sub(
        r'\bwww\.' + _URL_TOKEN + r'(?:(?:\s+barra\s+)' + _URL_TOKEN + r')+',
        '(disponível online)', text
    )
    return text


def process_text(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()

    # 1. Acentuação Forçada
    text = text.replace('Defendi', 'Defêndi')
    text = text.replace('secundariamente', 'secundáriamente')
    text = text.replace('COMtornos', 'contornos')

    # 2. Tradução de Siglas e Instituições
    text = text.replace('Ufis-Cár', 'Uéfis-Cár')
    text = text.replace('UFSCar', 'Uéfis-Cár')
    text = text.replace('Cepeusp', 'CêpÊ úspi')
    text = text.replace('Laramara', 'Lara mara')

    # 3. Expansão de Abreviações e Símbolos
    text = text.replace('Profa.', 'Professora')
    text = text.replace('Prof.', 'Professor')
    text = text.replace('e/ou', ', e, ou,')

    # Adaptações para audiobook: remove referências a elementos visuais/interativos
    text = re.sub(
        r'Para acessar o conte[uú]do,?\s*clique aqui\.?',
        'Para acessar esse conteúdo, consulte o índice.',
        text, flags=re.IGNORECASE
    )

    # Fonéticas aplicadas em process_pdf.py via phonetics.py (fonte unica)

    # Processos: format 123456/2021-1 to 1 2 3 4 5 6, barra 2021, dígito 1
    def replace_processo(match):
        num = " ".join(match.group(1))
        ano = match.group(2)
        dig = match.group(3)
        return f"{num}, barra {ano}, dígito {dig}"
    text = re.sub(r'\b(\d{5,})/(\d{4})-(\d{1,2})\b', replace_processo, text)

    # Datas: 06/11/2024 to 6 de novembro de 2024
    meses = {
        '01': 'janeiro', '1': 'janeiro',
        '02': 'fevereiro', '2': 'fevereiro',
        '03': 'março', '3': 'março',
        '04': 'abril', '4': 'abril',
        '05': 'maio', '5': 'maio',
        '06': 'junho', '6': 'junho',
        '07': 'julho', '7': 'julho',
        '08': 'agosto', '8': 'agosto',
        '09': 'setembro', '9': 'setembro',
        '10': 'outubro',
        '11': 'novembro',
        '12': 'dezembro'
    }
    def replace_data(match):
        dia = str(int(match.group(1))) # remove formato 0X
        mes = meses.get(match.group(2), match.group(2))
        ano = match.group(3)
        return f"{dia} de {mes} de {ano}"
    text = re.sub(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', replace_data, text)

    # Remove URLs — inutilizáveis em audiobook; substitui por referência discreta.
    # Captura https:// e a forma já-convertida com "barra", incluindo URLs com caracteres especiais.
    text = _remove_urls(text)

    # barra instead of / when between words.
    text = re.sub(r'(?<=\S)/(?=\S)', ' barra ', text)

    # 4. Regra de Respiro para Parênteses
    text = re.sub(r'\(([^)]+)\)', r'(,\1,)', text)

    # 5. Pausas de Listas e Aspas
    text = re.sub(r'“([^”]+)”', r',“\1”,', text)
    text = re.sub(r'"([^"]+)"', r',"\1",', text)

    # Enumerações longas e Oxford comma
    text = re.sub(r'(,\s*[^,]+?)(\s)e(\s)', r'\1,\2e\3', text)

    # Specific examples of long blocks from prompt and text
    text = text.replace('acessos e equidades', 'acessos, e equidades')
    text = text.replace('colaboração e diálogo', 'colaboração, e diálogo')
    text = text.replace('bem viver e conviver', 'bem viver, e conviver')
    text = text.replace('percebidas e atendidas', 'percebidas, e atendidas')
    text = text.replace('superaram muitos obstáculos e chegaram a lugares', 'superaram muitos obstáculos, e chegaram a lugares')

    out_path = filepath.replace('_TTS.txt', '_TTS_Processado.txt')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"Processed: {filepath} -> {out_path}")
    
    try:
        os.remove(filepath)
    except Exception as e:
        print(f"Could not remove {filepath}: {e}")

if __name__ == "__main__":
    files = glob.glob(str(ROOT / "texts" / "*_TTS.txt"))
    for f in files:
        if '_Processado' not in f:
            process_text(f)
    print("All extraction and processing complete.")
