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

# Ruta donde están tus PDFs
pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000003.Altamed\001_Production_invoices\01'

# Listar únicamente archivos PDF en esa carpeta
pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith('.pdf')]

for pdf_file in pdf_files:
    pdf_path = os.path.join(pdf_dir, pdf_file)
    text = extract_text_from_pdf(pdf_path)
    lines = text.split('\n')

    # Variables para almacenar la información que necesitamos
    invoice_number = None
    location_code = None
    service_location = None

    # Recorremos las líneas y buscamos cada frase
    for i, line in enumerate(lines):
        # 1) Invoice Number:
        if "Invoice Number:" in line:
            # Ejemplo de línea: "Invoice Number: BD0398587"
            parts = line.split("Invoice Number:")
            if len(parts) > 1:
                invoice_number = parts[1].strip()

        # 2) Location Code:
        if "Location Code:" in line:
            # Ejemplo de línea: "... TIN# 95-3020192 Location Code: 17034"
            parts = line.split("Location Code:")
            if len(parts) > 1:
                location_code = parts[1].strip()

        # 3) Service Location:
        # Observando tu PDF, la línea dice "Service Location:" y
        # el texto deseado (ej. "AMZFULTX5 - AMA1") está en la siguiente línea.
        if "Service Location:" in line:
            # Asegurémonos de que exista una línea siguiente
            if i + 1 < len(lines):
                # La siguiente línea contiene p.ej. "AMZFULTX5 - AMA1"
                service_location = lines[i + 1].strip()

    # Si las tres frases se encontraron, construimos el nuevo nombre
    if invoice_number and location_code and service_location:
        new_filename = f"{service_location} -{location_code} {invoice_number}.pdf"

        # Evitar que aparezcan diagonales '/' en el nombre
        new_filename = new_filename.replace('/', '-')

        old_path = os.path.join(pdf_dir, pdf_file)
        new_path = os.path.join(pdf_dir, new_filename)

        # Verificamos si ya existe un archivo con ese nombre
        if not os.path.exists(new_path):
            os.rename(old_path, new_path)
            print(f"Renombrado: {pdf_file} -> {new_filename}")
        else:
            print(f"No se puede renombrar {pdf_file} porque '{new_filename}' ya existe.")
    else:
        # Alguno de los datos no se encontró
        print(f"No se pudo renombrar '{pdf_file}' porque falta Invoice Number, Location Code o Service Location.")
