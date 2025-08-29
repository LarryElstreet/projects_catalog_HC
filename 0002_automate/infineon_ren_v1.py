import os
from PyPDF2 import PdfReader
import re


def extract_text_from_pdf(pdf_file):
    with open(pdf_file, 'rb') as f:
        reader = PdfReader(f)
        text = ''
        # 
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            text += page.extract_text()
    return text.strip()


pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000019.Infineon\000_production'


pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]

 
specific_phrase = "Location Code:"


for pdf_file in pdf_files:
    
    text = extract_text_from_pdf(os.path.join(pdf_dir, pdf_file))

    
    match = re.search(re.escape(specific_phrase) + r'\s*(.*)', text)
    if match:
        
        characters_after_phrase = match.group(1).strip()

        
        new_filename = characters_after_phrase + '_' + pdf_file

        
        os.rename(os.path.join(pdf_dir, pdf_file), os.path.join(pdf_dir, new_filename))
        print(f"Renamed {pdf_file} to {new_filename}")
    else:
        print(f"Specific phrase not found in {pdf_file}. Skipping renaming.")
