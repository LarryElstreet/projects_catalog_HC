import os
from PyPDF2 import PdfReader

def extract_text_from_pdf(pdf_file):
    """ Devuelve todo el texto de un PDF en un solo string. """
    with open(pdf_file, 'rb') as f:
        reader = PdfReader(f)
        text = ''
        for page in reader.pages:
            text += page.extract_text() or ''
    return text

pdf_dir = r'C:\Users\DavidMartinez\Inter-Con Security\ICS Billing - Invoices 2025\Amazon Fulfillment\Rename'

pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith('.pdf')]

for pdf_file in pdf_files:
    pdf_path = os.path.join(pdf_dir, pdf_file)
    text = extract_text_from_pdf(pdf_path)
    lines = text.split('\n')
    
    invoice_number = None
    location_code = None
    service_location = None

    for i, line in enumerate(lines):
        
        if "Invoice Number:" in line:
            
            parts = line.split("Invoice Number:")
            if len(parts) > 1:
                invoice_number = parts[1].strip()

        if "Location Code:" in line:
            parts = line.split("Location Code:")
            if len(parts) > 1:
                location_code = parts[1].strip()

        if "Service Location:" in line:
            
            if i + 1 < len(lines):
               
                service_location = lines[i + 1].strip()
    
    if invoice_number and location_code and service_location:
        new_filename = f"{service_location} -{location_code} {invoice_number}.pdf"
 
        new_filename = new_filename.replace('/', '-')

        old_path = os.path.join(pdf_dir, pdf_file)
        new_path = os.path.join(pdf_dir, new_filename)
    
        if not os.path.exists(new_path):
            os.rename(old_path, new_path)
            print(f"Renombrado: {pdf_file} -> {new_filename}")
        else:
            print(f"No se puede renombrar {pdf_file} porque '{new_filename}' ya existe.")
    else:
        print(f"No se pudo renombrar '{pdf_file}' porque falta Invoice Number, Location Code o Service Location.")
