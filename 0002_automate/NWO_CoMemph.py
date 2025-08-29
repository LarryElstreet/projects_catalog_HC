import os
import shutil
import fitz
import re
import pandas as pd


ruta_excel = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\02_excel_region\Regions.xlsx"
ruta_origen = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\01_invoices"
ruta_destino = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\03_folders\03_folders"


df = pd.read_excel(ruta_excel, usecols=[0, 2], dtype=str)
df.columns = ["Location Code", "Region"]
df["Location Code"] = df["Location Code"].str.strip().str.zfill(5)  
df["Region"] = df["Region"].str.strip()


referencia_a_region = dict(zip(df["Location Code"], df["Region"]))

def extraer_location_code(pdf_path):
    """
    Extrae el 'Location Code' de un archivo PDF utilizando expresiones regulares.
    """
    try:
        with fitz.open(pdf_path) as pdf:
            for page in pdf:
                texto = page.get_text("text")

                
                match = re.search(r"Location Code:\s*(\d{5})", texto)
                if match:
                    return match.group(1)  

    except Exception as e:
        print(f"Error leyendo {pdf_path}: {e}")

    return None  

def mover_facturas():
    """
    Mueve las facturas PDF a las carpetas correspondientes según su Location Code.
    """
    for archivo in os.listdir(ruta_origen):
        if archivo.lower().endswith(".pdf"):
            ruta_pdf = os.path.join(ruta_origen, archivo)
            location_code = extraer_location_code(ruta_pdf)

            if location_code:
                location_code = location_code.strip()
                if location_code in referencia_a_region:
                    region = referencia_a_region[location_code]
                    carpeta_region = os.path.join(ruta_destino, region)

                    if not os.path.exists(carpeta_region):
                        os.makedirs(carpeta_region)

                    shutil.move(ruta_pdf, os.path.join(carpeta_region, archivo))
                    print(f"Movido: {archivo} -> {carpeta_region}")
                else:
                    print(f"Location Code '{location_code}' no encontrado en Excel para {archivo}.")
            else:
                print(f"No se pudo extraer el Location Code de {archivo}. Posible formato incorrecto.")

mover_facturas()
