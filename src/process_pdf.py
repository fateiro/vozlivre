import fitz
import re
import os
import glob
import statistics
import unicodedata
from pathlib import Path
from phonetics import PHONETICS, apply_phonetics, generate_glossario

ROOT = Path(__file__).resolve().parent.parent

ARTICLES_MAP = [
    {"anchor": "Apresentação geral", "filename": "00_Apresentacao_Geral"},
    {"anchor": "Áudio 1: Mesa de abertura do evento LinCog", "filename": "Secao_1_Artigo_01_Audio_1_Mesa_de_abertura_do_evento_LinCog"},
    {"anchor": "Áudio 2: Conferência inaugural", "filename": "Secao_1_Artigo_02_Audio_2_Conferencia_inaugural"},
    {"anchor": "Arte de Karen Montija: entre visível e invisível", "filename": "Secao_1_Artigo_03_Arte_de_Karen_Montija"},
    
    {"anchor": "Apresentação de instituições parceiras", "filename": "Secao_2_Artigo_01_Apresentacao_de_instituicoes_parceiras"},
    {"anchor": "Laramara: do bebê à pessoa idosa", "filename": "Secao_2_Artigo_02_Laramara"},
    {"anchor": "Centro de Reabilitação Visual – Instituto dos Cegos de São José do Rio Preto-SP", "filename": "Secao_2_Artigo_03_Centro_de_Reabilitacao_Visual"},
    {"anchor": "Fundação Dorina Nowill para Cegos", "filename": "Secao_2_Artigo_04_Fundacao_Dorina_Nowill_para_Cegos"},
    {"anchor": "Instituto Jundiaiense Luiz Braille", "filename": "Secao_2_Artigo_05_Instituto_Jundiaiense_Luiz_Braille"},
    {"anchor": "Lar das Moças Cegas: Instituição Mantenedora do Centro de Educação e Reabilitação para", "filename": "Secao_2_Artigo_06_Lar_das_Mocas_Cegas"},
    {"anchor": "Relato de práticas de instituições especializadas: Lar das Moças Cegas Centro", "filename": "Secao_2_Artigo_07_Relato_de_praticas_de_instituicoes_especializadas"},
    
    {"anchor": "Cognição social/sociocognição: notas sobre a natureza social da cognição nos", "filename": "Secao_3_Artigo_01_Cognicao_social_sociocognicao"},
    {"anchor": "Desafios da avaliação das funções cognitivas em pessoas com restrições sensoriais", "filename": "Secao_3_Artigo_02_Desafios_da_avaliacao_das_funcoes_cognitivas"},
    {"anchor": "Escrever entre línguas: ortografia e outridades no português língua de herança", "filename": "Secao_3_Artigo_03_Escrever_entre_linguas"},
    {"anchor": "Línguas de herança como produto do contato linguístico", "filename": "Secao_3_Artigo_04_Linguas_de_heranca_como_produto"},
    {"anchor": "Complexidade e percepção em leitura secundada por audiodescrição:", "filename": "Secao_3_Artigo_05_Complexidade_e_percepcao_em_leitura"},
    {"anchor": "Metáforas situadas e gatilhos mentais: um olhar sobre cegos congênitos e videntes", "filename": "Secao_3_Artigo_06_Metaforas_situadas_e_gatilhos_mentais"},
    {"anchor": "Aprendizado do Braille por mulheres com cegueira adquirida:", "filename": "Secao_3_Artigo_07_Aprendizado_do_Braille_por_mulheres"},
    {"anchor": "Contexto de pessoas cegas congênitas em comparação a pessoas com baixa visão", "filename": "Secao_3_Artigo_08_Contexto_de_pessoas_cegas_congenitas"},
    {"anchor": "O olhar sobre a própria deficiência como estratégia de desconstrução do", "filename": "Secao_3_Artigo_09_O_olhar_sobre_a_propria_deficiencia"},
    {"anchor": "Adaptação de jogos para pessoas com deficiência visual", "filename": "Secao_3_Artigo_10_Adaptacao_de_jogos_para_pessoas"},
    {"anchor": "Áudio 3: Políticas científicas e políticas públicas de acessibilidade e inclusão", "filename": "Secao_3_Artigo_11_Audio_3_Politicas_cientificas_e_politicas_publicas"},
    {"anchor": "Áudio 4: Tecnologia assistiva a serviço da qualidade de vida da pessoa com", "filename": "Secao_3_Artigo_12_Audio_4_Tecnologia_assistiva_a_servico"},
    {"anchor": "Áudio 5: Condições oftalmológicas que podem levar à cegueira infantil", "filename": "Secao_3_Artigo_13_Audio_5_Condicoes_oftalmologicas"},

    {"anchor": "Uma análise dos recursos sintáticos presentes na arquitetura de", "filename": "Secao_4_Artigo_01_Uma_analise_dos_recursos_sintaticos"},
    {"anchor": "Análise funcional dos usos de longe de em língua portuguesa funcional", "filename": "Secao_4_Artigo_02_Analise_funcional_dos_usos_de_longe_de"},
    {"anchor": "Música, linguagem e neuroplasticidade no envelhecimento: implicações para a", "filename": "Secao_4_Artigo_03_Musica_linguagem_e_neuroplasticidade"},
    {"anchor": "Metáfora conceptual em charges políticas: o papel das informações visuais na", "filename": "Secao_4_Artigo_04_Metafora_conceptual_em_charges_politicas"},
    {"anchor": "A aquisição da linguagem e a apraxia de fala na infância − perspectivas teóricas", "filename": "Secao_4_Artigo_05_A_aquisicao_da_linguagem_e_a_apraxia"},
    {"anchor": "Leitura e cognição: processos de desenvolvimento da aquisição lexica", "filename": "Secao_4_Artigo_06_Leitura_e_cognicao_processos_de_desenvolvimento"},
    {"anchor": "Processamento linguístico-visual da espacialidade no português brasileiro", "filename": "Secao_4_Artigo_07_Processamento_linguistico_visual_da_espacialidade"},
    {"anchor": "O bilinguismo como um fator de reserva cognitiva em casos de Alzheimer", "filename": "Secao_4_Artigo_08_O_bilinguismo_como_um_fator_de_reserva_cognitiva"},
    {"anchor": "A influência da oralidade na escrita: marcas linguísticas na produção de alunos do", "filename": "Secao_4_Artigo_09_A_influencia_da_oralidade_na_escrita"},
    {"anchor": "Cognição multimodal na era digital: a relação entre fotografia e poesia no Instagram a", "filename": "Secao_4_Artigo_10_Cognicao_multimodal_na_era_digital"},
    {"anchor": "Processamento de metáforas nominais: um estudo de eye-tracking", "filename": "Secao_4_Artigo_11_Processamento_de_metaforas_nominais"},
    {"anchor": "Objetificação do corpo feminino: uma análise a partir de metáforas visuais", "filename": "Secao_4_Artigo_12_Objetificacao_do_corpo_feminino"},
    {"anchor": "Sororidade lusófona:", "filename": "Secao_4_Artigo_13_Sororidade_lusofona_construcao_da_relacao"},
    {"anchor": "A perspectiva sociocognitiva-discursiva e crítica nos estudos da linguagem:", "filename": "Secao_4_Artigo_14_A_perspectiva_sociocognitiva_discursiva_e_critica"},
    {"anchor": "Os livros e as novas tecnologias no ensino de língua portuguesa:", "filename": "Secao_4_Artigo_15_Os_livros_e_as_novas_tecnologias_no_ensino"},
    {"anchor": "Inter-relações no contexto de aculturamento por meio da Casa Brasil Liechtenstein:", "filename": "Secao_4_Artigo_16_Inter_relacoes_no_contexto_de_aculturamento"},
    {"anchor": "Intimidade desencarnada: estudo da categoria ghosting à luz da análise sociocognitiva e", "filename": "Secao_4_Artigo_17_Intimidade_desencarnada_estudo_da_categoria_ghosting"},
    {"anchor": "Terror e humor na produção de memes na pandemia:", "filename": "Secao_4_Artigo_18_Terror_e_humor_na_producao_de_memes"},
    {"anchor": "Aproximação às questões de assimilação de conteúdos e inibição de aprendizagem:", "filename": "Secao_4_Artigo_19_Aproximacao_as_questoes_de_assimilacao_de_conteudos"},
    {"anchor": "A multissensorialidade de pessoas cegas congênitas e a percepção de cores na", "filename": "Secao_4_Artigo_20_A_multissensorialidade_de_pessoas_cegas_congenitas"},
    {"anchor": "Autoeficácia: fundamentos e aplicações", "filename": "Secao_4_Artigo_21_Autoeficacia_fundamentos_e_aplicacoes"},
    {"anchor": "O impacto da conversação no desenvolvimento da produção oral em sala de aula", "filename": "Secao_4_Artigo_22_O_impacto_da_conversacao_no_desenvolvimento"},
    {"anchor": "Metodologias ativas e aprendizagem criativa", "filename": "Secao_4_Artigo_23_Metodologias_ativas_e_aprendizagem_criativa"},
    {"anchor": "Linguagem e ensino: proposta de prática pedagógica voltada para a diversidade", "filename": "Secao_4_Artigo_24_Linguagem_e_ensino_proposta_de_pratica_pedagogica"},
    {"anchor": "Storytelling no ensino de língua portuguesa e suas metáforas", "filename": "Secao_4_Artigo_25_Storytelling_no_ensino_de_lingua_portuguesa"},
    {"anchor": "Lacan e a pulsão escópica no Estallido Social chileno: o desejo usurpado das", "filename": "Secao_4_Artigo_26_Lacan_e_a_pulsao_escopica"},
    
    {"anchor": "Sobre os autores", "filename": "99_Sobre_os_Autores"}
]

def clean_hyphenation(text):
    return re.sub(r'[-\xad]\s*\n\s*', '', text)


def is_header_footer_or_pagenum(block_text, y0, y1, page_height):
    stripped = block_text.strip()
    if stripped.isdigit():
        return True
    if y1 < (page_height * 0.10) or y0 > (page_height * 0.90):
        if len(stripped) < 70:
            return True
    return False

def get_anchor_regex(anchor_str):
    anchor_str = unicodedata.normalize("NFC", anchor_str)
    escaped = re.escape(anchor_str).replace(r'\ ', r'\s+')
    return re.compile(escaped, re.IGNORECASE)

def reconstruct_paragraphs(text):
    blocks = text.split('\n\n')
    final_paragraphs = []
    terminal_punct = ('.', '?', '!', ':', '"', '”', '»', "'", ')')
    conjunctions = {'e', 'ou', 'de', 'da', 'do', 'com', 'por', 'para', 'a', 'o', 'os', 'as', 'um', 'uma', 'na', 'no', 'em', 'que'}
    
    for block in blocks:
        if not block.strip(): continue
        lines = block.split('\n')
        merged_block = ""
        for i, line in enumerate(lines):
            line = line.strip()
            if not line: continue
            if not merged_block:
                merged_block = line
                continue
            if line.startswith('•') or line.startswith('-') or line.startswith('·'):
                merged_block += "\n" + line
            else:
                merged_block += " " + line
        final_paragraphs.append(merged_block)

    merged_final = []
    current_para = ""
    for para in final_paragraphs:
        if not current_para:
            current_para = para
            continue
            
        ends_with_terminal = current_para.endswith(terminal_punct)
        ends_with_comma = current_para.endswith(',')
        words = current_para.split()
        ends_with_conjunction = False
        if words and words[-1].lower() in conjunctions:
            ends_with_conjunction = True
            
        force_merge = False
        if ends_with_comma or ends_with_conjunction:
            force_merge = True
        if para[0].islower():
            force_merge = True

        # Blocos curtos (nomes de autores, títulos de seção) não devem ser
        # fundidos com o bloco seguinte só porque ele começa com minúscula.
        # São elementos independentes (autor, subtítulo), não continuações de frase.
        if force_merge and not ends_with_comma and not ends_with_conjunction:
            if len(current_para.strip()) <= 60:
                force_merge = False

        if force_merge:
            current_para += " " + para
        else:
            merged_final.append(current_para)
            current_para = para
            
    if current_para:
        merged_final.append(current_para)
        
    return "\n\n".join(merged_final)

def process_pdf(pdf_path, test_mode=False, progress_callback=None):
    def _progress(msg):
        if progress_callback:
            progress_callback(msg)

    (ROOT / "texts").mkdir(exist_ok=True)
    for f in glob.glob(str(ROOT / "texts" / "*_TTS*.txt")):
        try: os.remove(f)
        except: pass

    _progress("Abrindo PDF...")
    doc = fitz.open(pdf_path)
    max_pages = len(doc)
    raw_blocks = []
    end_page = min(8 + 20, max_pages) if test_mode else max_pages
    
    skip_phrases = [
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
        "INTERFACES DO SABER: LINGUAGEM, COGNIÇÃO E CULTURA EM DEBATE"
    ]

    _progress(f"Extraindo texto de {end_page - 8} páginas...")
    for page_num in range(8, end_page):
        page = doc[page_num]
        blocks = page.get_text("blocks")
        page_height = page.rect.height
        
        x0_list = [b[0] for b in blocks if b[6] == 0 and b[4].strip() and not is_header_footer_or_pagenum(b[4], b[1], b[3], page_height)]
        median_x0 = statistics.median(x0_list) if x0_list else 70
        threshold_quote_x0 = median_x0 + 25 
        
        for b in blocks:
            x0, y0, x1, y1, text, block_no, block_type = b
            if block_type == 1:
                continue
                
            if is_header_footer_or_pagenum(text, y0, y1, page_height):
                continue
                
            text = clean_hyphenation(text)
            
            if x0 > threshold_quote_x0 and len(text.strip()) > 50:
                if text.strip()[-1] in ".!?:;":
                    text = f'"{text.strip()}"'
                    
            block_lines = text.split('\n')
            valid_lines = []
            for line in block_lines:
                line_stripped = line.strip()
                if not line_stripped: continue
                if line_stripped.replace(' ', '').isdigit(): continue
                if line_stripped.upper() in skip_phrases: continue
                valid_lines.append(line_stripped)
            
            if valid_lines:
                raw_blocks.append("\n".join(valid_lines))

    _progress("Reconstruindo parágrafos...")
    giant_raw_text = "\n\n".join(raw_blocks)
    giant_text = reconstruct_paragraphs(giant_raw_text)
    giant_text = unicodedata.normalize("NFC", giant_text)

    _progress("Localizando início do livro...")
    main_anchor_regex = get_anchor_regex("Apresentação geral")
    main_matches = list(main_anchor_regex.finditer(giant_text))
    if main_matches:
        book_start_idx = main_matches[-1].start()
        giant_text = giant_text[book_start_idx:]

    _progress(f"Detectando {len(ARTICLES_MAP)} capítulos...")
    section_indices = []
    for item in ARTICLES_MAP:
        regex = get_anchor_regex(item["anchor"])
        matches = list(regex.finditer(giant_text))
        valid_matches = []
        for m in matches:
            prefix = giant_text[max(0, m.start()-5):m.start()]
            if '•' in prefix:
                continue
            valid_matches.append(m)
            
        if valid_matches:
            match = valid_matches[0]  # Pega a primeira após página 8 (sumário excluído)
            section_indices.append({
                "filename": item["filename"],
                "start": match.start(),
                "match_text": match.group(0)
            })
        else:
            print(f"AVISO: Âncora não encontrada e será pulada: '{item['anchor']}'")

    section_indices.sort(key=lambda x: x["start"])
    
    if not section_indices:
        print("Erro crítico: Nenhuma âncora localizada.")
        return

    total_sections = len(section_indices)
    for i in range(total_sections):
        _progress(f"Salvando capítulo {i + 1} de {total_sections}...")
        start_idx = section_indices[i]["start"]
        
        if i + 1 < len(section_indices):
            end_idx = section_indices[i+1]["start"]
            section_text = giant_text[start_idx:end_idx].strip()
        else:
            section_text = giant_text[start_idx:].strip()

        # LIMPEZA DE BLOCO DE LIXO (REGEX MULTI-LINE E DOTALL PARA ANULAR QUEBRAS DE LINHA/R/N)
        garbage_regexes = [
            r'caminhos da inclusão.{0,50}?parceiras',
            r'caminhos da inclusão.{0,50}?diálogos com',
            r'entre vozes.{0,50}?abertura',
            r'interfaces do saber.{0,50}?debate',
            r'perspectivas e intersecções.{0,50}?inclusão'
        ]
        
        for gr in garbage_regexes:
            section_text = re.sub(gr, '', section_text, flags=re.IGNORECASE | re.DOTALL)
            
        # TAIL CLEANUP: Remover lixo que sobrou no final do artigo isolado (Seção N, balas cegas, etc)
        while True:
            changed = False
            if section_text.endswith("•") or section_text.endswith("·"):
                section_text = section_text[:-1].strip()
                changed = True
                
            match_secao = re.search(r'\n+SEÇÃO\s+\d+\s*$', section_text, re.IGNORECASE)
            if match_secao:
                section_text = section_text[:match_secao.start()].strip()
                changed = True
                
            if not changed:
                break
            
        section_paras = section_text.split('\n\n')
        
        parts = []
        current_part_text = ""
        for p in section_paras:
            if not p.strip(): continue
            p = apply_phonetics(p)
            
            if current_part_text and len(current_part_text) + len(p) + 2 > 19000:
                parts.append(current_part_text)
                current_part_text = p + "\n\n"
            else:
                current_part_text += p + "\n\n"
                
        if current_part_text:
            parts.append(current_part_text)
            
        for idx_part, part_text in enumerate(parts):
            suffix = f"_Parte{idx_part+1}" if len(parts) > 1 else ""
            out_name = ROOT / "texts" / f"{section_indices[i]['filename']}{suffix}_TTS.txt"
            with open(out_name, "w", encoding="utf-8") as f:
                f.write(part_text)

    generate_glossario()
            
    print(f"Relatório: A extração via mapeamento do Sumário foi um sucesso! Âncoras extraídas e compiladas.")

if __name__ == "__main__":
    print(f"---- INICIANDO NLP EXTRACTION (MODO ÂNCORAS ABSOLUTAS) ----")
    process_pdf(str(ROOT / "source" / "Livro.pdf"))
    print("---- SUCESSO: ARQUIVOS PRONTOS! ----")
