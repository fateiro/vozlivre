# -*- coding: utf-8 -*-
"""
FONTE ÚNICA de todas as regras fonéticas do projeto.

Regra: qualquer nova pronúncia vai AQUI e APENAS AQUI.
process_pdf.py e generate_next.py importam daqui.
Depois de alterar este arquivo, rode:
    python process_pdf.py
    python process_tts.py
para regenerar os TXT com as novas regras.
"""
import re

PHONETICS = {
    # ── Nomes estrangeiros / científicos ──────────────────────────────
    "Schwarzschild":    "Chuártz-chíud",
    "Heisenberg":       "Ráizenberg",
    "Bóson de Higgs":   "Bózon de Rígs",
    "bóson de Higgs":   "bózon de Rígs",
    "Lakoff":           "leicóf",
    "Vígotski":         "Vigótski",
    "Vygotsky":         "Vigótski",
    "Piaget":           "Piajê",
    "Bakhtin":          "Baktín",
    "Foucault":         "Fucô",
    "Chomsky":          "Tchômski",
    "Saussure":         "Sossír",
    "Skinner":          "Isquínner",
    "Lacan":            "Lacã",
    "Mindlin":          "Míndlin",
    "Erfurt Universität": "Érfurt Univérsitet",
    "Xiang":            "Xiã",
    "Zhang":            "Zã",
    "Nowill":           "nouil",
    "Rehberg":          "rêbérgui",
    "Buckeridge":       "buqueride",

    # ── Nomes próprios com pronúncia especial ─────────────────────────
    "Perpetua":         "Perpétua",
    "perpetua":         "perpétua",
    "Lie":              "Lié",          # Camila Lie Nakazone
    "Renata":           "Renáta",       # TTS diz Renatá; correto é Re-ná-ta
    "renata":           "renáta",
    "Reichel":          "Raquel",       # nome de origem alemã lido como Raquel
    "Cordoba":          "Córdoba",      # sem acento → TTS diz Cordóba; força CÓR-do-ba

    # ── Siglas em inglês ──────────────────────────────────────────────
    # Palavras inglesas comuns (ghosting, feedback, storytelling, design, etc.)
    # são pronunciadas corretamente pela voz pt-BR-Neural2-B sem substituição.
    "CEO":              "Ci-i-ô",

    # ── Termos médicos / científicos em português ─────────────────────
    # TTS pt-BR lê "oftalmologia" como "oftalmologista" — separação força pronúncia correta
    "Oftalmologia":     "Oftalmo logia",
    "oftalmologia":     "oftalmo logia",

    # ── Acento de intensidade em palavras comuns ──────────────────────
    # "criativa": penúltima = 'ti', mas TTS stresses 'á' → forçar acento em í
    "Criativa":         "Criatíva",
    "criativa":         "criatíva",
    # "programas": TTS diz prográmas com vogal oral; BP usa vogal nasal [ã] no 'gra' tônico
    "Programas":        "Progrãmas",
    "programas":        "progrãmas",
    # "zelam": TTS lê plano; BP correto é zé-lão (nasal + ditongo)
    "zelam":            "zélão",

    # ── Palavras com acento de intensidade ambíguo ────────────────────
    # TTS tem "conceptuais" no dicionário com prosódia errada (ênfase no U).
    # Troca c→s (idêntico fonético em pt-BR antes de e/i) para forçar leitura
    # por regras grafo-fonéticas: palavras terminadas em -ais são oxítonas.
    "Conceptuais":          "Conceptuaís",
    "conceptuais":          "conceptuaís",
    "Conceptuáis":          "Conceptuaís",
    "conceptuáis":          "conceptuaís",
    "Conceptu-ais":         "Conceptuaís",
    "conceptu-ais":         "conceptuaís",
    "Conseptuais":          "Conceptuaís",
    "conseptuais":          "conceptuaís",
    # Formas de conceptualiz* — espaço antes do sufixo evita travamento no TTS
    # (ordem: plurais antes de singulares, mais longas antes de mais curtas)
    "Conceptualizações":    "Conceptualiza ções",
    "conceptualizações":    "conceptualiza ções",
    "Conceptualizadores":   "Conceptualiza dores",
    "conceptualizadores":   "conceptualiza dores",
    "Conceptualizarmos":    "Conceptualiza rmos",
    "conceptualizarmos":    "conceptualiza rmos",
    "Conceptualizadas":     "Conceptualiza das",
    "conceptualizadas":     "conceptualiza das",
    "Conceptualizados":     "Conceptualiza dos",
    "conceptualizados":     "conceptualiza dos",
    "Conceptualização":     "Conceptualiza ção",
    "conceptualização":     "conceptualiza ção",
    "Conceptualizadora":    "Conceptualiza dora",
    "conceptualizadora":    "conceptualiza dora",
    "Conceptualizador":     "Conceptualiza dor",
    "conceptualizador":     "conceptualiza dor",
    "Conceptualizada":      "Conceptualiza da",
    "conceptualizada":      "conceptualiza da",
    "Conceptualizado":      "Conceptualiza do",
    "conceptualizado":      "conceptualiza do",
    "Conceptualizar":       "Conceptualiza r",
    "conceptualizar":       "conceptualiza r",
    "Conceptualmente":      "Conceptual mente",
    "conceptualmente":      "conceptual mente",
    "conceptualframework":  "conceptual framework",

    # ── Termos em português com acento forçado ────────────────────────
    "Córtex":           "Córtecs",
    "córtex":           "córtecs",
    "Alzheimer":        "Al-záimer",
    "Braille":          "Bráili",
    "braille":          "bráili",

    # ── Siglas federais / financiadoras ───────────────────────────────
    "CNPq":             "C N P Q",
    "CAPES":            "Cápis",
    "FAPESP":           "Fapéspi",
    "FNDCT":            "F N D C T",
    "MCTI":             "M C T I",
    "CNRTA":            "Cê-Êni-Érri-Tê-Á",
    "CTI":              "Cê-Tê-Í",

    # ── Universidades e institutos ────────────────────────────────────
    "UNICAMP":          "Unicâmpi",
    "UNESP":            "Unéspi",
    "UNIFESP":          "Uniféspi",
    "UFSCar":           "Uéfis-Cár",
    "UFRPE":            "U-Éfi-Érri-Pê-Ê",
    "UFF":              "Úfi",
    "UNISC":            "Unísci",
    "IFSP":             "I-Éfi-Ési-Pê",
    "USP":              "Úspi",
    "ECA-USP":          "Éca Úspi",
    "IEA-USP":          "I-E-A Úspi",
    "HC-FM-USP":        "Agá-Cê Éfi-Êmi Úspi",
    "FFLCH":            "Fêfêlésh",
    "IEA":              "I-E-A",
    "InRad":            "In-Rádi",
    "CEPEUSP":          "CêpÊ úspi",
    "CEP":              "Cépi",
    "CERDV":            "Cê-Érri-Dê-Vê",
    "CEDV":             "Cê-Ê-Dê-Vê",
    "UPMacau":          "U-Pê Macau",
    "LinC-USP-PD":      "Linci-Úspi-Pê-Dê",   # DEVE vir antes de LinC-USP
    "LinC-USP":         "link úspi",
    "LinCog":           "Lincógui",
    "LINCOG":           "Lincógui",
    "BBC":              "Bê-Bê-Cê",
    "USA":              "U-Ési-A",
    "EUA":              "Estados Unidos da América",

    # ── Abreviações bibliográficas ────────────────────────────────────
    "Et al.":           "e tal",
    "Et al":            "e tal",
    "et al.":           "e tal",
    "et al":            "e tal",

    # ── Siglas clínicas ───────────────────────────────────────────────
    "ASHA":             "Á-che-á",
    "Asha":             "Á-che-á",
    "AFI":              "Á-Efe-Í",        # Apraxia de Fala na Infância
    "AVC":              "Á-Vê-Cê",        # Acidente Vascular Cerebral
    "TDL":              "Tê-Dê-Êli",      # Transtorno do Desenvolvimento da Linguagem
    "CVCV":             "Cê-Vê-Cê-Vê",   # padrão silábico fonológico

    # ── Neuroimagem (PET-FDG DEVE vir antes de PET) ───────────────────
    "fMRI":             "Éfe-Êmi-Érri-Í",
    "PET-FDG":          "Pê-Ê-Tê-Éfe-Dê-Gê",
    "PET":              "Pê-Ê-Tê",
    "MEG":              "Êmi-Ê-Gê",
    "MRI":              "Êmi-Érri-Í",

    # ── Corpora e teorias ─────────────────────────────────────────────
    "COCA":             "Cócca",
    "TIMC":             "Tê-Í-Êmi-Cê",
    "WPA":              "Dúblio-Pê-Á",

    # ── Outros institutos ─────────────────────────────────────────────
    "FAETEC":           "Fatéque",

    # ── Expressões e editoras ─────────────────────────────────────────
    "Cia. das Letras":  "Companhia das Letras",  # DEVE vir antes de "Cia das"
    "Cia das Letras":   "Companhia das Letras",
}


def apply_phonetics(text: str) -> str:
    """Aplica todas as regras fonéticas ao texto."""
    text = _process_roman_contextual(text)
    text = _fix_hundreds_gender(text)
    for orig, phon in PHONETICS.items():
        pattern = r'\b' + re.escape(orig) + r'\b'
        text = re.sub(pattern, phon, text)
    return text


def _fix_hundreds_gender(text: str) -> str:
    """Expande números como '6800 consultas' para 'seis mil e oitocentas consultas'.

    O TTS pt-BR usa sempre a forma masculina dos centenas (oitocentOS, duzentoOS…)
    independentemente do substantivo seguinte. Esta função detecta o padrão
    <número terminando em centena 200–900> <palavra terminando em -as> e expande
    o número com a forma feminina correta.
    """
    _HUNDREDS_FEM = {
        2: 'duzentas',   3: 'trezentas',  4: 'quatrocentas',
        5: 'quinhentas', 6: 'seiscentas', 7: 'setecentas',
        8: 'oitocentas', 9: 'novecentas',
    }
    _THOUSANDS = {
        1: 'mil',           2: 'dois mil',      3: 'três mil',
        4: 'quatro mil',    5: 'cinco mil',      6: 'seis mil',
        7: 'sete mil',      8: 'oito mil',       9: 'nove mil',
        10: 'dez mil',      11: 'onze mil',      12: 'doze mil',
        13: 'treze mil',    14: 'quatorze mil',  15: 'quinze mil',
        16: 'dezesseis mil', 17: 'dezessete mil', 18: 'dezoito mil',
        19: 'dezenove mil', 20: 'vinte mil',
    }

    def _expand(match):
        n = int(match.group(1))
        word = match.group(2)
        hundreds_digit = (n % 1000) // 100
        if hundreds_digit < 2:
            return match.group(0)
        thousands = n // 1000
        if thousands not in _THOUSANDS and thousands != 0:
            return match.group(0)
        h_fem = _HUNDREDS_FEM[hundreds_digit]
        if thousands == 0:
            expanded = h_fem
        else:
            expanded = f"{_THOUSANDS[thousands]} e {h_fem}"
        return f"{expanded} {word}"

    # Números terminando em centenas 200–900 seguidos de palavra no feminino plural (-as)
    return re.sub(r'\b(\d*[2-9]00)\s+(\w+as)\b', _expand, text)


def _process_roman_contextual(text: str) -> str:
    roman_to_ordinal = {
        'I': 'PRIMEIRO', 'II': 'SEGUNDO', 'III': 'TERCEIRO', 'IV': 'QUARTO',
        'V': 'QUINTO', 'VI': 'SEXTO', 'VII': 'SÉTIMO', 'VIII': 'OITAVO',
        'IX': 'NONO', 'X': 'DÉCIMO', 'XI': 'DÉCIMO PRIMEIRO', 'XII': 'DÉCIMO SEGUNDO'
    }

    def repl_ordinal(match):
        num_str = match.group(1).upper()
        mapping = {'5': 'QUINTO', '1': 'PRIMEIRO', '2': 'SEGUNDO', '3': 'TERCEIRO', '4': 'QUARTO'}
        ord_word = mapping.get(num_str, roman_to_ordinal.get(num_str, num_str))
        return f"{ord_word} {match.group(2)}"

    pattern_ordinal = (
        r'\b(I{1,3}|IV|V|VI{0,3}|IX|X{1,2}|[1-9]|10|11|12)(?:\.|º|o)?\s+'
        r'(LinCog|LINCOG|Lincógui|Olimpíadas?|OPLH|Congresso|Simpósio|Capítulo|Edição|Salão|Colóquio|JEL)\b'
    )
    text = re.sub(pattern_ordinal, repl_ordinal, text, flags=re.IGNORECASE)

    roman_to_cardinal = {
        'I': 'UM', 'II': 'DOIS', 'III': 'TRÊS', 'IV': 'QUATRO', 'V': 'CINCO',
        'VI': 'SEIS', 'VII': 'SETE', 'VIII': 'OITO', 'IX': 'NOVE', 'X': 'DEZ',
        'XI': 'ONZE', 'XII': 'DOZE', 'XIII': 'TREZE', 'XIV': 'QUATORZE', 'XV': 'QUINZE',
        'XVI': 'DEZESSEIS', 'XVII': 'DEZESSETE', 'XVIII': 'DEZOITO', 'XIX': 'DEZENOVE',
        'XX': 'VINTE', 'XXI': 'VINTE E UM'
    }

    def repl_cardinal(match):
        roman = match.group(2).upper()
        return f"{match.group(1)}{roman_to_cardinal[roman]}" if roman in roman_to_cardinal else match.group(0)

    pattern_cardinal = r'(\b[Ss]éculo\s+)(I{1,3}|IV|V|VI{0,3}|IX|X{1,2}|XI{1,2}|X{0,2}IX|X{0,2}V|XX|XXI)\b'
    text = re.sub(pattern_cardinal, repl_cardinal, text)
    return text


def generate_glossario(path: str = "Glossario_Fonetico.md") -> None:
    """Gera o Glossário Fonético a partir do PHONETICS (documentação)."""
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Glossário Fonético\n\n")
        f.write("> Gerado automaticamente de `phonetics.py` — edite lá, não aqui.\n\n")
        f.write("Termo Original | Pronúncia TTS\n")
        f.write("--- | ---\n")
        for orig, phon in PHONETICS.items():
            f.write(f"`{orig}` | `{phon}`\n")
