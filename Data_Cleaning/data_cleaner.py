import pandas as pd
import numpy as np
import re

def clean_data(input_file, output_file):
    try:
        # Read the Excel file
        print("Reading Excel file...")
        df = pd.read_excel(input_file, engine='openpyxl')
        print(f"Successfully read file with {len(df)} rows and {len(df.columns)} columns")

        # Clean CUSTOMER_VERBATIM with special handling for empty/NA values
        def clean_verbatim(text):
            try:
                # Handle various types of empty/NA values
                if pd.isna(text) or str(text).strip() == '' or str(text).upper() in ['NA', 'N/A', 'NONE', 'NULL']:
                    return "NO DESCRIPTION PROVIDED"

                text = str(text)
                # Remove emojis and special characters
                text = text.encode('ascii', 'ignore').decode()
                # Convert to uppercase and remove extra whitespace
                text = ' '.join(text.upper().split())
                # Remove special characters except basic punctuation
                text = re.sub(r'[^A-Z0-9\s.,!?-]', '', text)
                return text if text.strip() else "NO DESCRIPTION PROVIDED"
            except Exception:
                return "NO DESCRIPTION PROVIDED"

        # Standardize OPTF_FAMLY_EMISSIOF_SYSTEM
        def standardize_emission_system(text):
            try:
                if pd.isna(text) or str(text).strip() == '':
                    return "NOT SPECIFIED"

                valid_codes = ['FTB', 'FF6', 'FUC', 'FUB', 'FUM', 'FT7', 'FUG', 'FUF']
                text = str(text).upper().strip()

                return text if text in valid_codes else "OTHER"
            except Exception:
                return "NOT SPECIFIED"

        print("Starting data cleaning...")

        # Clean CUSTOMER_VERBATIM
        print("Cleaning CUSTOMER_VERBATIM...")
        if 'CUSTOMER_VERBATIM' in df.columns:
            df['CUSTOMER_VERBATIM'] = df['CUSTOMER_VERBATIM'].apply(clean_verbatim)

        # Clean OPTF_FAMLY_EMISSIOF_SYSTEM
        print("Cleaning OPTF_FAMLY_EMISSIOF_SYSTEM...")
        if 'OPTF_FAMLY_EMISSIOF_SYSTEM' in df.columns:
            df['OPTF_FAMLY_EMISSIOF_SYSTEM'] = df['OPTF_FAMLY_EMISSIOF_SYSTEM'].apply(standardize_emission_system)

        # Handle all empty cells consistently across the dataframe
        print("Handling empty cells...")
        for column in df.columns:
            # Convert empty strings and whitespace to NaN
            df[column] = df[column].apply(lambda x: np.nan if isinstance(x, str) and not x.strip() else x)

            # Handle different types of columns
            if df[column].dtype == 'object':  # String columns
                df[column] = df[column].fillna('NOT PROVIDED')
            elif np.issubdtype(df[column].dtype, np.number):  # Numeric columns
                df[column] = df[column].fillna(0)
            else:  # Other types
                df[column] = df[column].fillna('NOT PROVIDED')

        # Clean up any remaining special characters in string columns
        print("Final cleaning of string columns...")
        for col in df.select_dtypes(include=['object']).columns:
            df[col] = df[col].apply(lambda x: re.sub(r'[^A-Z0-9\s.,!?-]', '',
                                                     str(x).upper()) if pd.notnull(x) else 'NOT PROVIDED')

        # Export to Excel
        print(f"Saving to {output_file}...")
        df.to_excel(output_file, index=False, engine='openpyxl')
        print("Data cleaning completed successfully!")

        summary = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "empty_cells_filled": df.isnull().sum().sum(),
            "unique_emission_systems": df[
                'OPTF_FAMLY_EMISSIOF_SYSTEM'].unique().tolist() if 'OPTF_FAMLY_EMISSIOF_SYSTEM' in df.columns else [],
            "cleaned_columns": list(df.columns)
        }

        # Add column-specific statistics
        if 'CUSTOMER_VERBATIM' in df.columns:
            summary["empty_verbatim_count"] = len(df[df['CUSTOMER_VERBATIM'] == 'NO DESCRIPTION PROVIDED'])

        if 'OPTF_FAMLY_EMISSIOF_SYSTEM' in df.columns:
            summary["emission_system_distribution"] = df['OPTF_FAMLY_EMISSIOF_SYSTEM'].value_counts().to_dict()

        return summary

    except Exception as e:
        print(f"Error reading or processing file: {str(e)}")
        return None


if __name__ == "__main__":
    try:
        input_file = "Data for Task 1.xlsx"
        output_file = "cleaned_data.xlsx"

        print("Starting data cleaning process...")
        summary = clean_data(input_file, output_file)

        if summary:
            print("\nCleaning Summary:")
            for key, value in summary.items():
                if isinstance(value, (list, dict)):
                    print(f"\n{key}:")
                    if isinstance(value, list):
                        for item in value:
                            print(f"  - {item}")
                    else:  # dict
                        for k, v in value.items():
                            print(f"  {k}: {v}")
                else:
                    print(f"{key}: {value}")

    except Exception as e:
        print(f"Error occurred: {str(e)}")