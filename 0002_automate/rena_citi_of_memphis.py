import os
import re
import pandas as pd
from PyPDF2 import PdfReader


pdf_dir = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\01_invoices'
excel_file = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\02_excel_region\Regions.xlsx'


try:
    df = pd.read_excel(excel_file, dtype=str)  
    df.columns = df.columns.str.strip()  
    region_lookup = dict(zip(df.iloc[:, 0], df.iloc[:, 2]))  
except Exception as e:
    print(f"Error al leer el archivo de Excel: {e}")
    exit()


def extract_text_from_pdf(pdf_file):
    try:
        with open(pdf_file, 'rb') as f:
            reader = PdfReader(f)
            text = ' '.join(page.extract_text() or '' for page in reader.pages)
        return text.strip()
    except Exception as e:
        print(f"Error leyendo {pdf_file}: {e}")
        return None


def search_phrase(text, phrase, pattern=r'\s*([\w\d\-/.]+)'):
    match = re.search(re.escape(phrase) + pattern, text)
    return match.group(1).strip() if match else None


def extract_location(text):
    match = re.search(r"Service Location:\s*MEMPHIS -\s*(.+)", text)
    return match.group(1).strip() if match else None


def sanitize_filename(filename):
    return re.sub(r'[\\/*?:"<>|]', "", filename)


pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]

for pdf_file in pdf_files:
    pdf_path = os.path.join(pdf_dir, pdf_file)
    
    
    text = extract_text_from_pdf(pdf_path)
    if not text:
        print(f"No se pudo extraer texto de {pdf_file}.")
        continue

    
    invoice_number = search_phrase(text, "Invoice Number:")
    location_code = search_phrase(text, "Location Code:")
    location = extract_location(text)

    
    region = region_lookup.get(location_code, "UNKNOWN")

    if region != "UNKNOWN" and location and invoice_number:
        
        new_filename = f"{region} -{location} {invoice_number}.pdf"
        new_filename = sanitize_filename(new_filename)

        new_filepath = os.path.join(pdf_dir, new_filename)

        if not os.path.exists(new_filepath):
            try:
                os.rename(pdf_path, new_filepath)
                print(f"Renombrado: {pdf_file} → {new_filename}")
            except Exception as e:
                print(f"Error al renombrar {pdf_file}: {e}")
        else:
            print(f"El archivo {new_filename} ya existe. Omitiendo renombrado.")
    else:
        print(f"No se encontraron todos los datos en {pdf_file}. Omitiendo.")
