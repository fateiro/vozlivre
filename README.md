# VozLivre — Pipeline PDF → Audiobook em Português Brasileiro

**Autores:** Flávio Augusto Monteiro · Luiz Felipe Monteiro

Pipeline automatizado para conversão de publicações acadêmicas em formato PDF para audiobook em português brasileiro, com correção fonética especializada, utilizando a API Google Cloud Text-to-Speech (voz neural pt-BR).

Desenvolvido no contexto do projeto **V LinCog — V Simpósio Internacional sobre Linguagem e Cognição** (IEA-USP, 2024), com foco em acessibilidade para pessoas com deficiência visual.

---

## Resumo

A produção de audiobooks de qualidade para textos acadêmicos em português brasileiro enfrenta desafios específicos: pronúncia incorreta de siglas, nomes estrangeiros, numerais com concordância de gênero e termos técnicos multilíngues. Este projeto propõe um pipeline modular e reproduzível que integra extração de texto estruturado a partir de PDF, normalização linguística, um glossário fonético editável e síntese de voz neural via Google Cloud TTS. O resultado é um audiobook navegável por meio de índice HTML interativo, projetado para atender aos princípios de acessibilidade universal.

---

## Arquitetura do pipeline

```
source/Livro.pdf  ──►  src/process_pdf.py  ──►  texts/*_TTS.txt
                                                        │
                                          src/process_tts.py  ◄──  src/phonetics.py
                                                        │
                                              texts/*_TTS_Processado.txt
                                                        │
                                          src/gcp_tts_audiobook.py
                                                        │
                                               audio_gerado/*.mp3
                                                        │
                                            index_audiobook.html  (índice interativo)
```

---

## Requisitos

- Python 3.11+
- Conta no [Google Cloud](https://cloud.google.com/) com a API **Text-to-Speech** habilitada
- Credenciais de service account (JSON) com permissão `texttospeech.synthesize`

```bash
pip install -r requirements.txt
export GOOGLE_APPLICATION_CREDENTIALS="/caminho/para/credenciais.json"
```

---

## Uso

### 1. Extração do PDF

```bash
python src/process_pdf.py
```

Lê `source/Livro.pdf` e gera um arquivo `texts/*_TTS.txt` por artigo/capítulo, com tratamento de hifenização, remoção de cabeçalhos/rodapés e identificação de estrutura de seções.

### 2. Normalização do texto

```bash
python src/process_tts.py
```

Aplica as regras fonéticas definidas em `src/phonetics.py`, remove URLs, normaliza pontuação e gera os arquivos `texts/*_TTS_Processado.txt` prontos para síntese.

### 3. Síntese de voz

```bash
# Todos os artigos
python src/gcp_tts_audiobook.py

# Artigo específico
python src/gcp_tts_audiobook.py --file Nome_TTS_Processado.txt

# Forçar regeneração
python src/gcp_tts_audiobook.py --force
```

Os arquivos de áudio são salvos em `audio_gerado/`.

### 4. Reaplicação de regras fonéticas

Para atualizar textos já processados sem reprocessar o PDF:

```bash
python src/patch_existing_files.py
```

### 5. Índice interativo

Abra `index_audiobook.html` em qualquer navegador. Cada entrada do sumário é clicável e aciona o player de áudio embutido. Os arquivos MP3 devem estar na subpasta `audio_gerado/`.

---

## Glossário Fonético (`phonetics.py`)

Fonte única e editável de todas as correções de pronúncia. Organizado por categorias:

| Categoria | Exemplos |
|---|---|
| Nomes estrangeiros | Vygotsky → Vigótski · Foucault → Fucô · Bakhtin → Baktín |
| Siglas clínicas e acadêmicas | fMRI → Éfe-Êmi-Érri-Í · CNPq → C N P Q · USP → Úspi |
| Acento prosódico ambíguo | conceptuais → conceptuaís · criativa → criatíva |
| Concordância de gênero | "6800 consultas" → "seis mil e oitocentas consultas" |
| Abreviações bibliográficas | et al. → e tal · Cia. das Letras → Companhia das Letras |
| Termos médicos | oftalmologia → oftalmo logia |

---

## Estrutura do projeto

```
├── README.md
├── LICENSE
├── requirements.txt
├── index_audiobook.html      # índice HTML interativo do audiobook
├── Run_Audiobook_Web.bat     # atalho para interface web (Windows)
│
├── src/                      # código-fonte do pipeline
│   ├── phonetics.py          # glossário fonético (fonte única de regras)
│   ├── process_pdf.py        # etapa 1 — extração e estruturação do PDF
│   ├── process_tts.py        # etapa 2 — normalização linguística
│   ├── gcp_tts_audiobook.py  # etapa 3 — síntese de voz (Google Cloud TTS)
│   ├── patch_existing_files.py  # atualização incremental de regras fonéticas
│   ├── generate_next.py      # geração sequencial de artigos
│   ├── gerador_audiobook.py  # orquestrador do pipeline completo
│   ├── app.py                # interface web (Flask)
│   └── templates/
│       └── index.html        # template da interface web
│
├── scripts/                  # utilitários e ferramentas auxiliares
│   ├── test_pronuncia.py
│   ├── extract_words.py
│   └── find_romans.py
│
├── audio_gerado/             # MP3s gerados (não versionados)
├── texts/                    # TXTs intermediários do pipeline (não versionados)
├── source/                   # PDF original (não versionado)
├── credentials/              # chave GCP (não versionada — NUNCA commitar)
└── output/                   # arquivos ZIP gerados (não versionados)
```

---

## Interface web

```bash
python src/app.py
```

Acesse `http://localhost:5000` para processar novos PDFs pela interface gráfica.

---

## Voz utilizada

`pt-BR-Neural2-B` — voz neural masculina em português brasileiro (Google Cloud TTS).  
Para substituir, edite a constante `VOICE_NAME` em `gcp_tts_audiobook.py`.

---

## Contexto acadêmico

Este pipeline foi desenvolvido para viabilizar a produção do audiobook da obra coletiva resultante do **V Simpósio Internacional sobre Linguagem e Cognição (V LinCog)**, realizado no **Instituto de Estudos Avançados da Universidade de São Paulo (IEA-USP)** em novembro de 2024, sob coordenação da Prof.ª Dr.ª Maria Célia Lima-Hernandes e equipe. O evento e a publicação têm como tema central "Diversidade, percepções, acessos e integração", com ênfase na inclusão de pessoas com deficiência visual.

---

## Como citar

```
MONTEIRO, Flávio Augusto; MONTEIRO, Luiz Felipe. VozLivre: pipeline automatizado
para produção de audiobooks acadêmicos em português brasileiro com correção fonética.
2024. Disponível em: https://github.com/fateiro/vozlivre
```

---

## Autores

**Flávio Augusto Monteiro**  
**Luiz Felipe Monteiro**

Projeto desenvolvido em colaboração com o **V LinCog / IEA-USP**, 2024.

---

## Licença

Código do pipeline: [MIT](LICENSE).  
O conteúdo do audiobook (textos e áudios) pertence aos respectivos autores e ao projeto V LinCog / IEA-USP — não está incluído neste repositório.
