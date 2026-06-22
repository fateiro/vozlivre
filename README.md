# PDF → Audiobook Pipeline (pt-BR)

Pipeline completo para converter livros acadêmicos em PDF para audiobook em português brasileiro, usando a voz neural do Google Cloud Text-to-Speech.

Desenvolvido para o projeto **V LinCog** (V Simpósio Internacional sobre Linguagem e Cognição — IEA-USP, 2024).

---

## Visão geral

```
PDF  ──►  process_pdf.py  ──►  *_TTS.txt
                                    │
                               process_tts.py
                                    │
                               *_TTS_Processado.txt
                                    │
                           gcp_tts_audiobook.py
                                    │
                               audio_gerado/*.mp3
```

---

## Requisitos

- Python 3.11+
- Conta no [Google Cloud](https://cloud.google.com/) com a API **Text-to-Speech** ativada
- Arquivo de credenciais JSON da service account (variable de ambiente `GOOGLE_APPLICATION_CREDENTIALS`)

```bash
pip install -r requirements.txt
export GOOGLE_APPLICATION_CREDENTIALS="/caminho/para/credenciais.json"
```

---

## Como usar

### 1. Extrair texto do PDF

```bash
python process_pdf.py Livro.pdf
```

Gera um arquivo `*_TTS.txt` por artigo, com limpeza de hifenização, cabeçalhos, notas de rodapé, etc.

### 2. Pós-processar o texto

```bash
python process_tts.py
```

Aplica regras fonéticas (`phonetics.py`), remove URLs, normaliza pontuação, e gera os `*_TTS_Processado.txt` prontos para síntese.

### 3. Gerar os MP3s

```bash
# Todos os artigos
python gcp_tts_audiobook.py

# Um artigo específico
python gcp_tts_audiobook.py --file Nome_do_Artigo_TTS_Processado.txt

# Forçar regeneração mesmo se o MP3 já existir
python gcp_tts_audiobook.py --force
```

Os arquivos de áudio são salvos em `audio_gerado/`.

### 4. Índice clicável

Abra `index_audiobook.html` em qualquer navegador. Cada título do sumário é clicável e toca o áudio correspondente diretamente no player embutido.

> Os arquivos MP3 devem estar na pasta `audio_gerado/` ao lado do HTML.

---

## Regras fonéticas (`phonetics.py`)

Fonte única de todas as correções de pronúncia. O TTS neural pt-BR às vezes erra:
- **Nomes estrangeiros**: Vygotsky → Vigótski, Foucault → Fucô, Bakhtin → Baktín
- **Siglas**: fMRI → Éfe-Êmi-Érri-Í, CNPq → C N P Q, USP → Úspi
- **Acento ambíguo**: conceptuais → conceptuaís, criativa → criatíva
- **Concordância de gênero**: "6800 consultas" → "seis mil e oitocentas consultas"
- **Abreviações**: et al. → e tal, Cia. das Letras → Companhia das Letras

Para reaplicar as regras a textos já gerados sem reprocessar o PDF:

```bash
python patch_existing_files.py
```

---

## Estrutura do projeto

```
├── phonetics.py              # fonte única de regras fonéticas
├── process_pdf.py            # etapa 1: PDF → TXT por artigo
├── process_tts.py            # etapa 2: TXT → TXT normalizado
├── gcp_tts_audiobook.py      # etapa 3: TXT → MP3 via GCP TTS
├── patch_existing_files.py   # re-aplica regras a TXTs existentes
├── generate_next.py          # gera o próximo artigo da fila
├── gerador_audiobook.py      # orquestrador do pipeline completo
├── app.py                    # interface web (Flask)
├── index_audiobook.html      # índice HTML interativo do audiobook
├── templates/
│   └── index.html            # template da interface web
├── scripts/                  # utilitários e ferramentas auxiliares
│   ├── test_pronuncia.py     # testa variações de pronúncia via TTS
│   ├── extract_words.py      # extrai vocabulário do texto
│   ├── find_romans.py        # detecta numerais romanos no texto
│   └── ...
├── audio_gerado/             # MP3s gerados (não versionados)
└── requirements.txt
```

---

## Interface web

```bash
python app.py
```

Acesse `http://localhost:5000` para usar a interface gráfica do pipeline.

---

## Voz utilizada

`pt-BR-Neural2-B` (Google Cloud TTS) — voz neural masculina em português brasileiro.

Para trocar a voz, edite a constante `VOICE_NAME` em `gcp_tts_audiobook.py`.

---

## Licença

Código do pipeline: MIT.  
O conteúdo do audiobook (textos e áudios) pertence aos respectivos autores e ao projeto V LinCog/IEA-USP.
