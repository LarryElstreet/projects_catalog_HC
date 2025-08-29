import os
import re
import pdfplumber
import xlsxwriter

# Fields in the exact order of columns you want:
FIELDS_ORDER = [
    "Document ID:",
    "Requested By:",
    "Email:",  # We'll treat this as the "first Email"
    "Point of Contact:",
    "POC Email:",
    "Email Address (To send Invoice To):",
    "Name:",
    "Email:"   # We'll treat this as the "second Email"
]

def extract_fields_union(pdf_path):
    """
    Reads the PDF text via pdfplumber, then uses a single regex to find
    label-value pairs. We include all relevant labels plus possible
    boundary labels (like "Phone #:") so we don't inadvertently capture
    beyond one field into the next.
    
    Returns a dict with keys from FIELDS_ORDER. The second occurrence
    of 'Email:' is stored separately as 'Email(second)' internally.
    """

    # 1) Load all PDF text
    with pdfplumber.open(pdf_path) as pdf:
        all_pages_text = []
        for page in pdf.pages:
            text = page.extract_text() or ""
            all_pages_text.append(text)
        full_text = "\n".join(all_pages_text)

    # 2) Define all possible labels that might appear on the same lines,
    #    including boundary labels (Phone #, Address, etc.):
    all_labels = [
        # Primary fields we want:
        "Document ID:",
        "Requested By:",
        "Email Address \\(To send Invoice To\\):",  # parentheses escaped
        "Email:",
        "Point of Contact:",
        "POC Email:",
        "Name:",
        # Potential boundaries / other labels seen on lines:
        "Phone #:",
        "POC Phone #:",
        "Address:",
        "Mailing Address of Department being billed",
        "Created By:",
        "Approved By:",
        "Department:"
        # ... add more if needed
    ]

    # 3) Build a union regex to capture (label + value) until we hit
    #    the next known label, newline, or end of text.
    pattern = (
        r"(?P<label>(" + "|".join(all_labels) + r"))"  # label group
        r"\s*"                                        # optional spaces
        r"(?P<value>.*?)(?="                          # capture value non-greedily until...
        + "|".join(all_labels)                        # next known label
        + r"|$|\n)"                                    # OR end-of-file OR newline
    )
    regex = re.compile(pattern, flags=re.IGNORECASE | re.DOTALL)

    # 4) Extract all matches in order:
    matches = regex.finditer(full_text)
    found_list = []
    for match in matches:
        raw_label = match.group("label")
        raw_value = match.group("value").strip()

        # Normalize the label (ignore case, unify to exact strings from FIELDS_ORDER)
        # We'll compare lowercased raw_label to find the correct canonical label:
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
            # This covers both the first and second "Email:" appearances
            label_str = "Email:"
        else:
            # Could be phone # or something else we only use as a boundary
            continue

        found_list.append((label_str, raw_value))

    # 5) We have a list of (label_str, raw_value) in the order they appear.
    #    Distinguish between first and second "Email:" and store the rest normally.
    results = {fld: "" for fld in FIELDS_ORDER}
    email_count = 0

    for (lbl, val) in found_list:
        if lbl == "Email:":
            email_count += 1
            if email_count == 1:
                # First Email
                if results["Email:"] == "":
                    results["Email:"] = val
            elif email_count == 2:
                # Second Email => store in a special key
                results["Email(second)"] = val
            # If there's a 3rd or 4th "Email:", ignore or handle as needed
        else:
            # For other labels, just store the value
            if lbl in results:
                results[lbl] = val

    return results

def main():
    # Adjust these paths to your actual environment
    folder_path = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000000.NotMine\000017.San_Bernardino_County\04_rgs_pdf"
    output_excel = r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0001.Accounts\000000.NotMine\000017.San_Bernardino_County\04_rgs_pdf\fields_output.xlsx"

    # Create Excel workbook
    workbook = xlsxwriter.Workbook(output_excel)
    worksheet = workbook.add_worksheet("Extracted Data")

    # We'll label the two Email columns differently in Excel:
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

    # Write header row
    worksheet.write(0, 0, "PDF File")
    for col_idx, col_name in enumerate(headers, start=1):
        worksheet.write(0, col_idx, col_name)

    row_index = 1

    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            pdf_path = os.path.join(folder_path, filename)
            print(f"Processing: {pdf_path}")

            # Extract fields
            data_dict = extract_fields_union(pdf_path)

            # Retrieve the second email from 'Email(second)' if present
            second_email_val = data_dict.get("Email(second)", "")

            # Write one row per PDF
            worksheet.write(row_index, 0, filename)
            worksheet.write(row_index, 1, data_dict["Document ID:"])
            worksheet.write(row_index, 2, data_dict["Requested By:"])
            worksheet.write(row_index, 3, data_dict["Email:"])  # first Email
            worksheet.write(row_index, 4, data_dict["Point of Contact:"])
            worksheet.write(row_index, 5, data_dict["POC Email:"])
            worksheet.write(row_index, 6, data_dict["Email Address (To send Invoice To):"])
            worksheet.write(row_index, 7, data_dict["Name:"])
            worksheet.write(row_index, 8, second_email_val)      # second Email

            row_index += 1

    workbook.close()
    print(f"Done! Data saved to: {output_excel}")

if __name__ == "__main__":
    main()
