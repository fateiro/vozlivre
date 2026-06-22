import json
import re

def process_log():
    lines = []
    # Using the same mapping and extraction loop quickly
    from process_pdf import process_pdf, ARTICLES_MAP, get_anchor_regex
    pass

# Instead I will just import the existing objects from process_pdf to introspect the `giant_text`
import process_pdf

doc = process_pdf.fitz.open("c:/Projeto_Audiobook/Livro.pdf")
max_pages = len(doc)
full_text_lines = []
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
    "SEÇÃO 4"
]

for page_num in range(8, min(max_pages, len(doc))):
    page = doc[page_num]
    blocks = page.get_text("blocks")
    page_height = page.rect.height
    
    x0_list = [b[0] for b in blocks if b[6] == 0 and b[4].strip() and not process_pdf.is_header_footer_or_pagenum(b[4], b[1], b[3], page_height)]
    median_x0 = process_pdf.statistics.median(x0_list) if x0_list else 70
    threshold_quote_x0 = median_x0 + 25 
    
    for b in blocks:
        x0, y0, x1, y1, text, block_no, block_type = b
        if block_type == 1:
            full_text_lines.append("[INSERIR AUDIODESCRIÇÃO AQUI]")
            continue
            
        if process_pdf.is_header_footer_or_pagenum(text, y0, y1, page_height):
            continue
            
        text = process_pdf.clean_hyphenation(text)
        
        if x0 > threshold_quote_x0 and len(text.strip()) > 50:
            if text.strip()[-1] in ".!?:;":
                text = f'"{text.strip()}"'
                
        block_lines = text.split('\n')
        for line in block_lines:
            line_stripped = line.strip()
            if not line_stripped: continue
            if line_stripped.replace(' ', '').isdigit(): continue
            if line_stripped in skip_phrases: continue
            full_text_lines.append(line_stripped)

paragraphs = []
current_para = ""
for line in full_text_lines:
    if current_para:
        if line[0].islower() or current_para[-1] in [',', ';', ':', ' ']:
            current_para += " " + line
        elif current_para.startswith('"') and current_para.endswith('"') and len(current_para) > 1:
            paragraphs.append(current_para)
            current_para = line
        else:
            paragraphs.append(current_para)
            current_para = line
    else:
        current_para = line
if current_para:
    paragraphs.append(current_para)

giant_text = "\n\n".join(paragraphs)

print("Finding Sororidade...")
idx = giant_text.find("Sororidade")
if idx != -1:
    print(repr(giant_text[max(0, idx-50):idx+100]))
else:
    print("Not found.")
for item in process_pdf.ARTICLES_MAP:
    regex = process_pdf.get_anchor_regex(item["anchor"])
    # find MULTIPLE matches to see if the anchor repeats
    matches = list(regex.finditer(giant_text))
    if matches:
        # Use first match
        match = matches[0]
        section_indices.append({
            "filename": item["filename"],
            "start": match.start(),
            "matches_count": len(matches)
        })

section_indices.sort(key=lambda x: x["start"])

for x in section_indices:
    print(f"{x['start']} - {x['filename']}")
        
print("DUMP COMPLETE.")
