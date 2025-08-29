#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import zipfile
import fitz
import pandas as pd

# Rutas
ruta_excel   = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\02_excel_region\Regions.xlsx"
ruta_origen  = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\01_invoices"
ruta_destino = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000018.City_of_Memphis\03_zips"

# 1) Cargar Excel de regiones y crear diccionario
df = pd.read_excel(ruta_excel, usecols=[0, 2], dtype=str)
df.columns = ["Location Code", "Region"]
df["Location Code"] = df["Location Code"].str.strip().str.zfill(5)
df["Region"] = df["Region"].str.strip()
referencia_a_region = dict(zip(df["Location Code"], df["Region"]))

def extraer_location_code(pdf_path):
    """
    Extrae el 'Location Code' de un archivo PDF (PyMuPDF).
    """
    try:
        with fitz.open(pdf_path) as pdf:
            for page in pdf:
                texto = page.get_text("text")
                m = re.search(r"Location\s*Code[:\s]*([A-Za-z0-9\-]+)", texto)
                if m:
                    return m.group(1).strip()
    except Exception as e:
        print(f"⚠️ Error leyendo {os.path.basename(pdf_path)}: {e}")
    return None

def mover_facturas_zip():
    """
    Por cada PDF en ruta_origen, extrae su Location Code,
    busca la región y lo añade al ZIP correspondiente.
    """
    os.makedirs(ruta_destino, exist_ok=True)

    for archivo in os.listdir(ruta_origen):
        if not archivo.lower().endswith(".pdf"):
            continue

        ruta_pdf = os.path.join(ruta_origen, archivo)
        loc_code = extraer_location_code(ruta_pdf)

        if not loc_code:
            print(f"❌ No se pudo extraer Location Code de {archivo}")
            continue

        region = referencia_a_region.get(loc_code)
        if not region:
            print(f"❌ Location Code '{loc_code}' no está en Excel para {archivo}")
            continue

        # Nombre y ruta del ZIP de la región
        zip_name = f"{region}.zip"
        zip_path = os.path.join(ruta_destino, zip_name)

        # Abrimos (o creamos) el ZIP en modo 'a' (append) y añadimos el PDF
        try:
            with zipfile.ZipFile(zip_path, mode="a", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.write(ruta_pdf, arcname=archivo)
            # Opcional: eliminar el PDF original para que sólo quede dentro del ZIP
            os.remove(ruta_pdf)
            print(f"✅ Agregado: {archivo} → {zip_name}")
        except Exception as e:
            print(f"⚠️ Error al comprimir {archivo} en {zip_name}: {e}")

if __name__ == "__main__":
    mover_facturas_zip()
