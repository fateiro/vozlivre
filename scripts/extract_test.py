import fitz

def test_extraction(pdf_path, num_pages=5):
    doc = fitz.open(pdf_path)
    for i in range(min(num_pages, len(doc))):
        page = doc[i]
        with open("test_output.txt", "a", encoding="utf-8") as f:
            f.write(f"--- PAGE {i+1} ---\n")
            f.write(page.get_text())
            f.write("\n\n")

if __name__ == "__main__":
    # Clear file first
    with open("test_output.txt", "w", encoding="utf-8") as f:
        pass
    test_extraction("Livro.pdf", 20)
