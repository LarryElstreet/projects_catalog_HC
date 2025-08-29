import os
from PyPDF2 import PdfReader
import re

def extract_text_from_pdf(pdf_file):
    with open(pdf_file, 'rb') as f:
        reader = PdfReader(f)
        text = ''
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            text += page.extract_text()
    return text.strip()

pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000003.Altamed\001_Production_invoices\01'

pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]

specific_phrases = ["Service Location:", "Service Period", "Invoice Number:"]

for pdf_file in pdf_files:
    text = extract_text_from_pdf(os.path.join(pdf_dir, pdf_file))
    extracted_elements = []
    all_phrases_found = True

    for phrase in specific_phrases:
        match = re.search(re.escape(phrase) + r'\s*(.*?)\s', text)
        if match:
            if phrase == "Service Period":
                lines = text.split('\n')
                phrase_index = next((i for i, line in enumerate(lines) if phrase in line), None)

                if phrase_index is not None and phrase_index + 1 < len(lines):
                    next_line = lines[phrase_index + 1].strip()
                    extracted_element = f"{next_line[6:10]}.{next_line[0:2]}"
                else:
                    print(f"Unable to find data below 'Service Period' in {pdf_file}")
                    all_phrases_found = False
                    break
            else:
                extracted_element = match.group(1).strip()

            extracted_elements.append(extracted_element)
        else:
            print(f"Phrase '{phrase}' not found in {pdf_file}.")
            all_phrases_found = False
            break

    if all_phrases_found:
        new_filename = '_'.join(extracted_elements) + '.pdf'
        new_filename = new_filename.replace('/', '-')

        os.rename(os.path.join(pdf_dir, pdf_file), os.path.join(pdf_dir, new_filename))
        print(f"Renamed {pdf_file} to {new_filename}")
    else:
        print(f"Skipping renaming of {pdf_file} due to missing phrase(s).")
