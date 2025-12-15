# APS Market Intelligence - Scoring Engine
# Date: 2025-10-20
# Implements APS Score v2.0, Tiers, and CCI

import pandas as pd
import numpy as np
from datetime import datetime

from aps_config import SCORING_CONFIG, APS_TIERS, CURRENT_DATE

def calculate_equity_percent(est_value: float, loan_balance: float) -> float:
    """
    Calculate Equity % = ((EstValue - TotalLoanBal) / EstValue) * 100
    """
    if pd.isna(est_value) or pd.isna(loan_balance) or est_value == 0:
        return np.nan
    
    equity = ((est_value - loan_balance) / est_value) * 100
    
    # Cap at reasonable bounds
    return max(0, min(100, equity))

def calculate_ltv_percent(est_value: float, loan_balance: float) -> float:
    """
    Calculate LTV % = (TotalLoanBal / EstValue) * 100
    """
    if pd.isna(est_value) or pd.isna(loan_balance) or est_value == 0:
        return np.nan
    
    ltv = (loan_balance / est_value) * 100
    
    # Cap at reasonable bounds
    return max(0, min(100, ltv))

def calculate_loan_age_months(last_loan_date: pd.Timestamp) -> int:
    """
    Calculate Loan_Age_Mo = floor((today - LastLoanDate) / 30 days)
    """
    if pd.isna(last_loan_date):
        return np.nan
    
    try:
        delta = CURRENT_DATE - last_loan_date
        months = int(delta.days / 30)
        
        # Cap at reasonable bounds
        return max(0, min(600, months))
    except:
        return np.nan

def calculate_aps_score(equity_pct: float, ltv_pct: float, loan_age_mo: int) -> float:
    """
    APS_Score v2.0 = 0.4 * Equity% + 0.3 * (100 - LTV%) + 30 * (Loan_Age_Mo / 60)
    
    Components:
    - Equity component: 40% weight
    - Inverse LTV component: 30% weight  
    - Loan age component: 30% weight (normalized to 0-30 range)
    
    Score range: 0-100
    """
    if pd.isna(equity_pct) or pd.isna(ltv_pct) or pd.isna(loan_age_mo):
        return np.nan
    
    cfg = SCORING_CONFIG
    
    # Component calculations
    equity_component = cfg["equity_weight"] * equity_pct
    ltv_component = cfg["ltv_weight"] * (100 - ltv_pct)
    age_component = cfg["age_factor"] * (loan_age_mo / cfg["age_divisor"])
    
    score = equity_component + ltv_component + age_component
    
    # Cap at 0-100
    return max(0, min(100, score))

def calculate_aps_tier(aps_score: float) -> str:
    """
    Assign APS Tier based on score:
    - Tier 1 (Platinum): >= 80
    - Tier 2 (Gold): >= 60 and < 80
    - Tier 3 (Silver/Nurture): < 60
    """
    if pd.isna(aps_score):
        return "Unknown"
    
    cfg = SCORING_CONFIG
    
    if aps_score >= cfg["tier_1_threshold"]:
        return APS_TIERS[1]  # Platinum
    elif aps_score >= cfg["tier_2_threshold"]:
        return APS_TIERS[2]  # Gold
    else:
        return APS_TIERS[4]  # Nurture

def calculate_cci(aps_score: float, loan_age_mo: int) -> float:
    """
    CCI (Customer Conversion Index) = 0.6 * (Score/100) + 0.4 * (Loan_Age_Mo/60)
    
    Combines score quality with loan maturity for lead prioritization
    Range: 0-1.0
    """
    if pd.isna(aps_score) or pd.isna(loan_age_mo):
        return np.nan
    
    cfg = SCORING_CONFIG
    
    score_component = cfg["cci_score_weight"] * (aps_score / 100)
    age_component = cfg["cci_age_weight"] * (loan_age_mo / cfg["age_divisor"])
    
    cci = score_component + age_component
    
    # Cap at 0-1
    return max(0, min(1, cci))

def apply_scoring(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all scoring calculations to dataframe
    
    Requires columns: EstValue, TotalLoanBal, LastLoanDate
    Creates columns: Equity %, LTV %, Loan_Age_Mo, APS_Score, APS_Tier, CCI
    """
    
    print("[Scoring] Calculating derived metrics...")
    
    # Calculate Equity %
    df["Equity %"] = df.apply(
        lambda row: calculate_equity_percent(row.get("EstValue"), row.get("TotalLoanBal")),
        axis=1
    )
    
    # Calculate LTV %
    df["LTV %"] = df.apply(
        lambda row: calculate_ltv_percent(row.get("EstValue"), row.get("TotalLoanBal")),
        axis=1
    )
    
    # Calculate Loan Age (Months)
    df["Loan_Age_Mo"] = df["LastLoanDate"].apply(calculate_loan_age_months)
    
    # Calculate APS Score v2.0
    df["APS_Score"] = df.apply(
        lambda row: calculate_aps_score(
            row.get("Equity %"), 
            row.get("LTV %"), 
            row.get("Loan_Age_Mo")
        ),
        axis=1
    )
    
    # Assign APS Tier
    df["APS_Tier"] = df["APS_Score"].apply(calculate_aps_tier)
    
    # Calculate CCI
    df["CCI"] = df.apply(
        lambda row: calculate_cci(
            row.get("APS_Score"), 
            row.get("Loan_Age_Mo")
        ),
        axis=1
    )
    
    print(f"[Scoring] Complete - {len(df)} records scored")
    
    # Print summary stats
    print(f"  Median Equity %: {df['Equity %'].median():.1f}%")
    print(f"  Median LTV %: {df['LTV %'].median():.1f}%")
    print(f"  Median Loan Age: {df['Loan_Age_Mo'].median():.0f} months")
    print(f"  Median APS Score: {df['APS_Score'].median():.1f}")
    
    # Tier distribution
    tier_counts = df["APS_Tier"].value_counts()
    print(f"  Tier Distribution:")
    for tier, count in tier_counts.items():
        pct = (count / len(df)) * 100
        print(f"    {tier}: {count} ({pct:.1f}%)")
    
    return df