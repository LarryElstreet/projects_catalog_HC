from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

def delete_rows_and_columns_before_table(file_path):
    wb = load_workbook(filename=file_path)

    for sheet_name in wb.sheetnames:
        sheet = wb[sheet_name]

        # Determine the table start row and column
        table_start_row = None
        table_start_column = None

        for row in sheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    table_start_row = cell.row
                    table_start_column = cell.column
                    break
            if table_start_row is not None:
                break

        if table_start_row is not None and table_start_column is not None:
            # Delete rows before the table starts
            for row in range(1, table_start_row):
                sheet.delete_rows(1)

            # Delete columns before the table starts
            for col in range(1, table_start_column):
                sheet.delete_cols(1)

            # Find the last column with data and delete it
            last_column = sheet.max_column
            for col in range(last_column, table_start_column - 1, -1):
                column_values = [cell.value for cell in sheet[get_column_letter(col)] if cell.value is not None]
                if len(column_values) > 0:
                    # Found the last column with data, delete it
                    sheet.delete_cols(col)
                    break

    # Save the modified workbook
    wb.save(file_path)

# Example usage:
file_path = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0004. Peers\Testing_folder\2-2024 Corporate - Commercial Invoice from FBG.xlsx'
delete_rows_and_columns_before_table(file_path)
