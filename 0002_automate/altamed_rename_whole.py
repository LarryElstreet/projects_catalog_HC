import os
from PyPDF2 import PdfReader
import re

def extract_text_from_pdf(pdf_file):
    """Extrae todo el texto de un PDF."""
    try:
        with open(pdf_file, 'rb') as f:
            reader = PdfReader(f)
            text = ''
            for page in reader.pages:
                text += page.extract_text() or ''
        return text
    except Exception as e:
        print(f"Error leyendo {pdf_file}: {e}")
        return ""

def sanitize_filename(name):
    """Elimina caracteres no permitidos en nombres de archivo."""
    return re.sub(r'[\\/*?:"<>|]', "", name)

# Directorio con tus PDFs
pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000003.Altamed\001_Production_invoices\01'

# Frases base
phrase_location_code    = r"Location Code:"
phrase_invoice_number   = r"Invoice Number:"
phrase_service_location = r"Service Location:"
# Intentamos con ":" primero
phrase_customer_ref_colon = r"Customer Reference:"

# Iterar sobre cada PDF
for fname in os.listdir(pdf_dir):
    if not fname.lower().endswith('.pdf'):
        continue
    path = os.path.join(pdf_dir, fname)
    text = extract_text_from_pdf(path)
    if not text:
        continue

    # Extraemos los campos obligatorios
    location_code    = re.search(re.escape(phrase_location_code) + r"\s*(.*)", text)
    invoice_number   = re.search(re.escape(phrase_invoice_number)  + r"\s*(.*)", text)
    service_location = re.search(re.escape(phrase_service_location)+ r"\s*(.*)", text)

    location_code    = location_code.group(1).strip()    if location_code    else None
    invoice_number   = invoice_number.group(1).strip()   if invoice_number   else None
    service_location = service_location.group(1).strip() if service_location else None

    # Intentamos extraer Customer Reference con ":"
    cust_ref_match = re.search(re.escape(phrase_customer_ref_colon) + r"\s*(.*)", text)
    customer_ref = cust_ref_match.group(1).strip() if cust_ref_match else None

    # Fallback: buscar encabezado y tomar la línea siguiente
    if not customer_ref:
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if "Service Period" in line and "Customer Reference" in line:
                # asumimos que la línea i+1 tiene: [ServicePeriod] [CustomerRefTokens...] Net [Término] [DueDate]
                if i+1 < len(lines):
                    data = lines[i+1].strip()
                    # regex: arranca con la fecha o rango, luego captura todo hasta "Net <número>"
                    m = re.search(r'^[\d/]+(?:-[\d/]+)?\s+(.*?)\s+Net\s+\d+', data)
                    if m:
                        customer_ref = m.group(1).strip()
                break

    # Solo renombrar si tenemos los 3 campos base
    if location_code and invoice_number and service_location:
        parts = [
            sanitize_filename(location_code),
            sanitize_filename(invoice_number),
            sanitize_filename(service_location)
        ]
        # agregamos customer_ref si existe
        if customer_ref:
            parts.append(sanitize_filename(customer_ref))

        new_name = "_".join(parts) + ".pdf"
        new_path = os.path.join(pdf_dir, new_name)

        if not os.path.exists(new_path):
            try:
                os.rename(path, new_path)
                print(f"Renombrado: '{fname}' → '{new_name}'")
            except Exception as e:
                print(f"Error renombrando '{fname}': {e}")
        else:
            print(f"Ya existe '{new_name}', se omite.")
    else:
        print(f"Faltan campos en '{fname}', no se renombra.")
