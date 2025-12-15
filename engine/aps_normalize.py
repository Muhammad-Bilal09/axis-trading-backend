# APS Market Intelligence - Data Normalization & Header Mapping
# Date: 2025-10-20

import pandas as pd
import numpy as np
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
import re

from engine.aps_config import (
    ALIASES_DIR, REQUIRED_HEADERS, DATE_FORMATS, CURRENT_DATE
)

def load_alias_map() -> Dict[str, Any]:
    """Load vendor alias mapping from JSON"""
    alias_file = ALIASES_DIR / "vendor_alias_map.json"
    if not alias_file.exists():
        raise FileNotFoundError(f"Alias map not found: {alias_file}")
    
    with open(alias_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def find_matching_column(df_columns: list, alias_list: list) -> str:
    """
    Find first matching column from alias list in dataframe columns
    Case-insensitive and handles extra whitespace
    """
    df_cols_normalized = {col.strip().lower(): col for col in df_columns}
    
    for alias in alias_list:
        alias_normalized = alias.strip().lower()
        if alias_normalized in df_cols_normalized:
            return df_cols_normalized[alias_normalized]
    
    return None

def map_headers(df: pd.DataFrame) -> pd.DataFrame:
    """Map vendor-specific headers to standardized APS schema"""
    alias_map = load_alias_map()
    
    # Create mapping dictionary
    column_mapping = {}
    
    # Owner Name
    if match := find_matching_column(df.columns, alias_map.get("owner_name_aliases", [])):
        column_mapping[match] = "Owner Name"
    
    # Mail Address
    if match := find_matching_column(df.columns, alias_map.get("mail_address_aliases", [])):
        column_mapping[match] = "Mail Address"
    
    # Property Address
    if match := find_matching_column(df.columns, alias_map.get("property_address_aliases", [])):
        column_mapping[match] = "Property Address"
    
    # City
    if match := find_matching_column(df.columns, alias_map.get("city_aliases", [])):
        column_mapping[match] = "City"
    
    # State
    if match := find_matching_column(df.columns, alias_map.get("state_aliases", [])):
        column_mapping[match] = "State"
    
    # ZIP
    if match := find_matching_column(df.columns, alias_map.get("zip_aliases", [])):
        column_mapping[match] = "ZIP"
    
    # Estimated Value
    if match := find_matching_column(df.columns, alias_map.get("value_aliases", [])):
        column_mapping[match] = "EstValue"
    
    # Total Loan Balance
    if match := find_matching_column(df.columns, alias_map.get("loan_balance_aliases", [])):
        column_mapping[match] = "TotalLoanBal"
    
    # Last Loan Date
    if match := find_matching_column(df.columns, alias_map.get("loan_date_aliases", [])):
        column_mapping[match] = "LastLoanDate"
    
    # Rename columns
    df = df.rename(columns=column_mapping)
    
    return df

def clean_currency(value: Any) -> float:
    """Convert currency strings to float"""
    if pd.isna(value):
        return np.nan
    
    if isinstance(value, (int, float)):
        return float(value)
    
    # Remove currency symbols, commas, spaces
    cleaned = str(value).replace('$', '').replace(',', '').replace(' ', '').strip()
    
    try:
        return float(cleaned)
    except:
        return np.nan

def clean_percentage(value: Any) -> float:
    """Convert percentage strings to float"""
    if pd.isna(value):
        return np.nan
    
    if isinstance(value, (int, float)):
        return float(value)
    
    # Remove % symbol
    cleaned = str(value).replace('%', '').strip()
    
    try:
        return float(cleaned)
    except:
        return np.nan

def parse_date(value: Any) -> pd.Timestamp:
    """Parse date from various formats"""
    if pd.isna(value):
        return pd.NaT
    
    if isinstance(value, pd.Timestamp):
        return value
    
    # Try each format
    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(value, format=fmt)
        except:
            continue
    
    # Try pandas flexible parser as last resort
    try:
        return pd.to_datetime(value)
    except:
        return pd.NaT

def clean_zip(value: Any) -> str:
    """Clean and standardize ZIP codes"""
    if pd.isna(value):
        return ""
    
    # Remove decimals, keep only first 5 digits
    zip_str = str(value).split('.')[0].split('-')[0].strip()
    
    # Pad with zeros if needed
    if zip_str.isdigit() and len(zip_str) < 5:
        zip_str = zip_str.zfill(5)
    
    return zip_str[:5] if zip_str else ""

def normalize_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and convert data types"""
    
    # Currency fields
    if "EstValue" in df.columns:
        df["EstValue"] = df["EstValue"].apply(clean_currency)
    
    if "TotalLoanBal" in df.columns:
        df["TotalLoanBal"] = df["TotalLoanBal"].apply(clean_currency)
    
    # Date fields
    if "LastLoanDate" in df.columns:
        df["LastLoanDate"] = df["LastLoanDate"].apply(parse_date)
    
    # ZIP codes
    if "ZIP" in df.columns:
        df["ZIP"] = df["ZIP"].apply(clean_zip)
    
    # String fields - strip whitespace
    string_fields = ["Owner Name", "Mail Address", "Property Address", "City", "State"]
    for field in string_fields:
        if field in df.columns:
            df[field] = df[field].astype(str).str.strip()
            df[field] = df[field].replace(['nan', 'None', ''], np.nan)
    
    return df

def normalize_and_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Main normalization pipeline:
    1. Map vendor headers to standard schema
    2. Clean data types
    3. Will call scoring in next step
    """
    
    print(f"[Normalize] Input shape: {df.shape}")
    
    # Step 1: Map headers
    df = map_headers(df)
    print(f"[Normalize] Headers mapped")
    
    # Step 2: Clean data types
    df = normalize_data_types(df)
    print(f"[Normalize] Data types cleaned")
    
    # Check for required columns
    missing_cols = [col for col in ["EstValue", "TotalLoanBal", "LastLoanDate"] 
                    if col not in df.columns]
    
    if missing_cols:
        print(f"[WARNING] Missing required columns for scoring: {missing_cols}")
    
    return df