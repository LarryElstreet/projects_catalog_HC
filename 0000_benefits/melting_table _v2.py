import pandas as pd
from openpyxl import load_workbook

# Load the Excel file
file_path = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0004. Peers\Testing_folder\2024 Corporate - Commercial Invoice from FBG.xlsx'
wb = load_workbook(filename=file_path)

# Initialize an empty list to store DataFrames for each sheet
dfs = []

# Iterate through each sheet in the Excel file
for sheet_name in wb.sheetnames:
    # Read data from the current sheet into a DataFrame
    df = pd.read_excel(file_path, sheet_name=sheet_name)
    
    # Add a column to identify the sheet name
    df['SheetName'] = sheet_name
    
    # Append the DataFrame to the list
    dfs.append(df)

# Concatenate all DataFrames into a single DataFrame
combined_data = pd.concat(dfs, ignore_index=True)

# Define the identifier columns
identifier_columns = ['PrimarySSN', 'LastName', 'FirstName', 'BenefitPeriod', 'Division']

# Verify that the columns exist in the DataFrame
for col in identifier_columns:
    if col not in combined_data.columns:
        print(f"Column '{col}' is not present in the DataFrame.")

# Proceed with further processing only if all identifier columns are present
if all(col in combined_data.columns for col in identifier_columns):
    # Reshape the DataFrame to create a tall table
    tall_table = pd.melt(
        frame=combined_data,
        id_vars=identifier_columns + ['SheetName'],  # Add SheetName to id_vars
        var_name='Column',
        value_name='Value'
    )

    # Save the tall table to a new Excel file if needed
    tall_table_file_path = r'C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\0004. Peers\Testing_folder\tall_tablet.xlsx'
    tall_table.to_excel(tall_table_file_path, index=False)

    print("Tall table saved to", tall_table_file_path)
else:
    print("Cannot proceed due to missing columns.")
