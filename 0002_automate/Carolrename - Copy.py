import os
from PyPDF2 import PdfReader
import re

# Function to extract text from a PDF file
def extract_text_from_pdf(pdf_file):
    with open(pdf_file, 'rb') as f:
        reader = PdfReader(f)
        text = ''
        # Extract text from each page
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            text += page.extract_text()
    return text.strip()

# Directory containing the PDF files
pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000003.Altamed\001_Production_invoices\01'

# List all PDF files in the directory
pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]

# Specify the phrases to locate
specific_phrases = ["Amazon SW - ", "Service Period", "Invoice Number:"]

# Iterate through each PDF file
for pdf_file in pdf_files:
    # Extract text from the PDF file
    text = extract_text_from_pdf(os.path.join(pdf_dir, pdf_file))

    # Initialize variables to store extracted elements
    extracted_elements = []

    # Flag to track if all phrases are found
    all_phrases_found = True

    # Search for each specific phrase in the text
    for phrase in specific_phrases:
        # Search for the specific phrase in the text
        match = re.search(re.escape(phrase) + r'\s*(.*?)\s', text)
        if match:
            # Get the characters following the specific phrase
            if phrase == "Service Period":
                # Assuming table structure, find the line index of the phrase
                lines = text.split('\n')
                phrase_index = next((i for i, line in enumerate(lines) if phrase in line), None)

                # Get the characters below the phrase in the table
                if phrase_index is not None and phrase_index + 1 < len(lines):
                    next_line = lines[phrase_index + 1].strip()
                    # Extract characters 1-2 and 6-10 from the next line, separated by a period
                    extracted_element = f"{next_line[6:10]}.{next_line[0:2]}"
                else:
                    print(f"Unable to find data below 'Service Period' in {pdf_file}")
                    all_phrases_found = False
                    break
            else:
                # Get the characters following the specific phrase
                extracted_element = match.group(1).strip()

            extracted_elements.append(extracted_element)
        else:
            print(f"Phrase '{phrase}' not found in {pdf_file}.")
            all_phrases_found = False
            break  # Exit the loop if any phrase is not found

    # If all phrases are found, construct the new filename and rename the file
    if all_phrases_found:
        # Construct the new filename by joining extracted elements with underscores
        new_filename = '_'.join(extracted_elements) + '.pdf'

        # Replace forward slashes with dashes in the new filename
        new_filename = new_filename.replace('/', '-')

        # Rename the file with the new filename
        os.rename(os.path.join(pdf_dir, pdf_file), os.path.join(pdf_dir, new_filename))
        print(f"Renamed {pdf_file} to {new_filename}")
    else:
        print(f"Skipping renaming of {pdf_file} due to missing phrase(s).")
