import fitz
import re

def get_word_list(pdf_path):
    doc = fitz.open(pdf_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"
    
    # Simple word tokenization
    words = re.findall(r'\b[A-Za-zÀ-ÿ]+\b', full_text)
    
    # Find all capitalized words (names, acronyms)
    capitalized = set(w for w in words if w.isupper() and len(w) > 1) # Acronyms
    title_case = set(w for w in words if w.istitle()) # Names
    
    # We might also look for words containing non-portuguese character sequences, 
    # but let's just dump all title case and upper case words and unique words that aren't common portuguese.
    # To keep list small, maybe just looking at words > 5 chars for title case
    
    with open("words_to_evaluate.txt", "w", encoding="utf-8") as f:
        f.write("ACRONYMS:\n")
        f.write("\n".join(sorted(capitalized)))
        f.write("\n\nTITLE CASE (potential names/jargon):\n")
        f.write("\n".join(sorted(title_case)))
        
if __name__ == "__main__":
    get_word_list("Livro.pdf")
