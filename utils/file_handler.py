import pandas as pd
import streamlit as st
from datetime import datetime

def load_file(file):
    """Load excel file into dataframe with proper data type handling"""

    if file is None:
        return None

    try:
        # load file based on extension
        if file.name.endswith('.csv'):
            df = pd.read_csv(file)
        elif file.name.endswith('.xlsx') or file.name.endswith('.xls'):
            df = pd.read_excel(file)
        else:
            print("Unsupported file format")
            return None

        # clean and process the data
        df = clean_transaction_data(df)

        st.success(f"Successfully loaded {len(df)} records from {file.name}")
        return df
    except Exception as e:
        st.error(f"Error loading {file.name}: {str(e)}")
        return None

def clean_transaction_data(df):
    """Clean and standardize transaction data"""

    if df.empty:
        return df

    # convert Transaction Date to datetime
    if 'Transaction Date' in df.columns:
        df['Transaction Date'] = pd.to_datetime(df['Transaction Date'], format='%d-%b-%Y %H:%M', errors='coerce')
    else:
        st.warning("Column 'Transaction Date' not found in data")

    # clean amount column, remove commas and convert to float
    if 'Amount' in df.columns:
        df['Amount_Clean'] = df['Amount'].astype(str).str.replace(',', '').str.replace('R', '').str.strip()
        df['Amount_Clean'] = pd.to_numeric(df['Amount_Clean'], errors='coerce')
    else:
        st.warning("Column 'Amount' not found in data")

    # add derived columns for analysis
    if 'Transaction Date' in df.columns:
        df['Transaction_month'] = df['Transaction Date'].dt.strftime('%Y-%m')
        df['Transaction_Day'] = df['Transaction Date'].dt.strftime('%Y-%m-%d')
        df['Transaction_Hour'] = df['Transaction Date'].dt.hour
    else:
        df['Transaction_month'] = None
        df['Transaction_Day'] = None
        df['Transaction_Hour'] = None

    return df

def validate_data_structure(df, file_type="transaction"):
    """Validate the dataframe has the expected structure"""
    required_columns = ['Transaction Date', 'Amount', 'Customer Name', 'Type']

    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        st.warning(f"Missing expected columns: {missing_columns}")
        st.info("Available columns: " + ",".join(df.columns.tolist()))
        return False
    return True