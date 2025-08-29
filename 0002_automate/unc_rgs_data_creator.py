import os
import re
import pdfplumber
import xlsxwriter

FIELDS_ORDER = [
    "Document ID:",
    "Requested By:",
    "Email:",
    "Point of Contact:",
    "POC Email:",
    "Email Address (To send Invoice To):",
    "Name:",
    "Email:"
]

def extract_fields_union(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        all_pages_text = []
        for page in pdf.pages:
            text = page.extract_text() or ""
            all_pages_text.append(text)
        full_text = "\n".join(all_pages_text)
    all_labels = [
        "Document ID:",
        "Requested By:",
        "Email Address \\(To send Invoice To\\):",
        "Email:",
        "Point of Contact:",
        "POC Email:",
        "Name:",
        "Phone #:",
        "POC Phone #:",
        "Address:",
        "Mailing Address of Department being billed",
        "Created By:",
        "Approved By:",
        "Department:"
    ]
    pattern = (
        r"(?P<label>(" + "|".join(all_labels) + r"))\s*(?P<value>.*?)(?="
        + "|".join(all_labels)
        + r"|$|\n)"
    )
    regex = re.compile(pattern, flags=re.IGNORECASE | re.DOTALL)
    matches = regex.finditer(full_text)
    found_list = []
    for match in matches:
        raw_label = match.group("label")
        raw_value = match.group("value").strip()
        label_lower = raw_label.lower().replace("(", "").replace(")", "")
        if "document id:" in label_lower:
            label_str = "Document ID:"
        elif "requested by:" in label_lower:
            label_str = "Requested By:"
        elif "email address to send invoice to:" in label_lower:
            label_str = "Email Address (To send Invoice To):"
        elif "point of contact:" in label_lower:
            label_str = "Point of Contact:"
        elif "poc email:" in label_lower:
            label_str = "POC Email:"
        elif "name:" in label_lower:
            label_str = "Name:"
        elif "email:" in label_lower:
            label_str = "Email:"
        else:
            continue
        found_list.append((label_str, raw_value))
    results = {fld: "" for fld in FIELDS_ORDER}
    email_count = 0
    for (lbl, val) in found_list:
        if lbl == "Email:":
            email_count += 1
            if email_count == 1:
                if results["Email:"] == "":
                    results["Email:"] = val
            elif email_count == 2:
                results["Email(second)"] = val
        else:
            if lbl in results:
                results[lbl] = val
    return results

def main():
    folder_path = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000000.NotMine\000017.San_Bernardino_County\04_rgs_pdf"
    output_excel = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000000.NotMine\000017.San_Bernardino_County\04_rgs_pdf\fields_output.xlsx"
    workbook = xlsxwriter.Workbook(output_excel)
    worksheet = workbook.add_worksheet("Extracted Data")
    headers = [
        "Document ID:",
        "Requested By:",
        "Email (1):",
        "Point of Contact:",
        "POC Email:",
        "Email Address (To send Invoice To):",
        "Name:",
        "Email (2):"
    ]
    worksheet.write(0, 0, "PDF File")
    for col_idx, col_name in enumerate(headers, start=1):
        worksheet.write(0, col_idx, col_name)
    row_index = 1
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            pdf_path = os.path.join(folder_path, filename)
            data_dict = extract_fields_union(pdf_path)
            second_email_val = data_dict.get("Email(second)", "")
            worksheet.write(row_index, 0, filename)
            worksheet.write(row_index, 1, data_dict["Document ID:"])
            worksheet.write(row_index, 2, data_dict["Requested By:"])
            worksheet.write(row_index, 3, data_dict["Email:"])
            worksheet.write(row_index, 4, data_dict["Point of Contact:"])
            worksheet.write(row_index, 5, data_dict["POC Email:"])
            worksheet.write(row_index, 6, data_dict["Email Address (To send Invoice To):"])
            worksheet.write(row_index, 7, data_dict["Name:"])
            worksheet.write(row_index, 8, second_email_val)
            row_index += 1
    workbook.close()

if __name__ == "__main__":
    main()
