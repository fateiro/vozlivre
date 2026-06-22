import os
import re

roman_regex = re.compile(r'\b(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIII|XIV|XV|XVI|XVII|XVIII|XIX|XX|XXI|XXII)\b')
files = [f for f in os.listdir('.') if f.endswith('_TTS.txt')]

contexts = []
for file in files:
    with open(file, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            # To avoid "C" and "D" issues if we included them, we restrict to common ones up to XXII.
            # Let's find matches
            for match in roman_regex.finditer(line):
                roman = match.group(1)
                # Let's get context (e.g., 30 chars before and after)
                start = max(0, match.start() - 40)
                end = min(len(line), match.end() + 40)
                context = line[start:end].strip()
                contexts.append(f"{file}[{i+1}]: ...{context}...")

with open("roman_contexts.txt", "w", encoding="utf-8") as f:
    for c in contexts:
        f.write(c + "\n")
print(f"Encontramos {len(contexts)} casos de potenciais romanos.")
