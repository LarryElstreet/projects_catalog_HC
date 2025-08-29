import os
from PyPDF2 import PdfReader
import re

# Function to extract text from a PDF file
def extract_text_from_pdf(pdf_file):
    with open(pdf_file, 'rb') as f:
        reader = PdfReader(f)
        text = ''
        # Extract text from each page
        for page in reader.pages:
            extracted_text = page.extract_text()
            if extracted_text:
                text += extracted_text
    return text.strip()

# Directory containing the PDF files
pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000003.Altamed\001_Production_invoices\01'

# List all PDF files in the directory
pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]

# Specify the phrases to locate
specific_phrase = "Service Location:"
specific_phrase_two = "Invoice Number:"

# Iterate through each PDF file
for pdf_file in pdf_files:
    # Extract text from the PDF file
    text = extract_text_from_pdf(os.path.join(pdf_dir, pdf_file))

    # Search for the specific phrases in the text
    match_invoice = re.search(re.escape(specific_phrase) + r'\s*(.*)', text)
    match_location = re.search(re.escape(specific_phrase_two) + r'\s*(.*)', text)

    # Check if both matches are successful
    if match_invoice and match_location:
        characters_after_invoice = match_invoice.group(1).strip()
        characters_after_location = match_location.group(1).strip()

        # Construct the new filename by adding characters after the phrases at the beginning
        new_filename = characters_after_invoice + ' - ' + characters_after_location + '.pdf'

        # Rename the file with the new filename
        os.rename(os.path.join(pdf_dir, pdf_file), os.path.join(pdf_dir, new_filename))
        print(f"Renamed {pdf_file} to {new_filename}")
    else:
        print(f"Specific phrase not found in {pdf_file}. Skipping renaming.")

