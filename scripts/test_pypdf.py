import pypdf

reader = pypdf.PdfReader("Livro.pdf")
text = ""
for i in range(min(5, len(reader.pages))):
    text += reader.pages[i].extract_text() + "\n\n"

with open("test_pypdf_output.txt", "w", encoding="utf-8") as f:
    f.write(text)
print(f"Extracted {len(text)} bytes")
