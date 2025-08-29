import os
from PyPDF2 import PdfReader
import re

# Function to extract text from a PDF file
def extract_text_from_pdf(pdf_file):
    try:
        with open(pdf_file, 'rb') as f:
            reader = PdfReader(f)
            text = ''
            # Extract text from each page
            for page_num in range(len(reader.pages)):
                page = reader.pages[page_num]
                text += page.extract_text()
        return text.strip()
    except Exception as e:
        print(f"Error reading {pdf_file}: {e}")
        return None

# Directory containing the PDF files
pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000003.Altamed\001_Production_invoices\01'

# List all PDF files in the directory
pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]

# Specify the phrases to locate
phrase_invoice_number = "Location Code:"
phrase_date = "Invoice Number:"
phrase_amount = "Service Location:"
phrase_service_location = "Customer Reference"  # New phrase added

# Function to search for a phrase and extract text from the line below it
def search_phrase_below(text, phrase):
    lines = text.splitlines()  # Split the text into lines
    for i, line in enumerate(lines):
        if phrase in line:
            if i + 1 < len(lines):  # Check if there's a line below
                return lines[i + 1].strip()  # Return the line below
    return None

# Function to sanitize the filename
def sanitize_filename(filename):
    return re.sub(r'[\\/*?:"<>|]', "", filename)

# Iterate through each PDF file
for pdf_file in pdf_files:
    # Extract text from the PDF file
    text = extract_text_from_pdf(os.path.join(pdf_dir, pdf_file))
    
    if text is None:
        continue

    # Search for specific phrases in the text
    invoice_number = search_phrase_below(text, phrase_invoice_number)
    invoice_date = search_phrase_below(text, phrase_date)
    total_amount = search_phrase_below(text, phrase_amount)
    service_location = search_phrase_below(text, phrase_service_location)  # New extraction

    if invoice_number and invoice_date and total_amount and service_location:
        # Construct the new filename by using the extracted variables
        new_filename = f"{invoice_number}_{invoice_date}_{total_amount}_{service_location}.pdf"
        new_filename = sanitize_filename(new_filename)

        # Check if the new filename already exists
        new_filepath = os.path.join(pdf_dir, new_filename)
        if not os.path.exists(new_filepath):
            try:
                # Rename the file with the new filename
                os.rename(os.path.join(pdf_dir, pdf_file), new_filepath)
                print(f"Renamed {pdf_file} to {new_filename}")
            except Exception as e:
                print(f"Error renaming {pdf_file} to {new_filename}: {e}")
        else:
            print(f"File {new_filename} already exists. Skipping renaming.")
    else:
        print(f"Specific phrases not found in {pdf_file}. Skipping renaming.")
