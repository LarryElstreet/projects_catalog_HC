import os
import shutil
import fitz  # PyMuPDF para leer PDFs
import pandas as pd

# Definir las rutas
ruta_excel = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000017.San_Bernardino_County\02_excel_prod\Regions_RGS.xlsx"
ruta_origen = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000017.San_Bernardino_County\01_invoices"
ruta_destino = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000017.San_Bernardino_County\03_folders"

# Cargar el archivo Excel con la relación Customer Reference -> Región
df = pd.read_excel(ruta_excel, usecols=[0, 1], dtype=str)  # Columnas A y B
df.columns = ["Customer Reference", "Region"]  # Renombramos columnas para facilidad

# Crear un diccionario para acceso rápido
referencia_a_region = dict(zip(df["Customer Reference"], df["Region"]))

def extraer_customer_reference(pdf_path):
    """Extrae el Customer Reference del PDF"""
    try:
        with fitz.open(pdf_path) as pdf:
            for page in pdf:
                texto = page.get_text("text")
                for linea in texto.split("\n"):
                    if "RGS_" in linea:
                        palabras = linea.split()
                        for palabra in palabras:
                            if palabra.startswith("RGS_") and palabra[4:].isdigit() and len(palabra) == 21:
                                return palabra
    except Exception as e:
        print(f"Error leyendo {pdf_path}: {e}")
    return None

def mover_facturas():
    """Procesa los PDFs, encuentra su región y los mueve al destino"""
    for archivo in os.listdir(ruta_origen):
        if archivo.lower().endswith(".pdf"):
            ruta_pdf = os.path.join(ruta_origen, archivo)
            customer_ref = extraer_customer_reference(ruta_pdf)

            if customer_ref and customer_ref in referencia_a_region:
                region = referencia_a_region[customer_ref]
                carpeta_region = os.path.join(ruta_destino, region)

                # Crear carpeta si no existe
                if not os.path.exists(carpeta_region):
                    os.makedirs(carpeta_region)

                # Mover el archivo
                shutil.move(ruta_pdf, os.path.join(carpeta_region, archivo))
                print(f"Movido: {archivo} -> {carpeta_region}")
            else:
                print(f"No se encontró referencia para {archivo}.")

# Ejecutar el proceso
mover_facturas()
