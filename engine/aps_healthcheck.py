# APS Market Intelligence - 18-Point Health Check
# Date: 2025-10-20

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any

from aps_config import (
    OUTPUT_DIR, ASSETS_DIR, REQUIRED_HEADERS, 
    HEALTH_CHECK_CONFIG, LOGO_FILE
)

def health_check(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Execute 18-point data quality health check
    
    Returns dictionary with check results
    """
    
    results = {}
    cfg = HEALTH_CHECK_CONFIG
    
    # ===== FILE & STRUCTURE CHECKS =====
    
    # 1. Output directory writable
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        results["1_output_writable"] = "✓ PASS"
    except Exception as e:
        results["1_output_writable"] = f"✗ FAIL: {str(e)}"
    
    # 2. Logo file exists
    logo_path = ASSETS_DIR / LOGO_FILE
    if logo_path.exists():
        results["2_logo_exists"] = "✓ PASS"
    else:
        results["2_logo_exists"] = f"✗ FAIL: Missing {LOGO_FILE}"
    
    # 3. Rows present
    row_count = len(df)
    if row_count >= cfg["min_rows"]:
        results["3_rows_present"] = f"✓ PASS ({row_count} rows)"
    else:
        results["3_rows_present"] = f"✗ FAIL: Only {row_count} rows"
    
    # 4. No duplicate headers
    duplicate_cols = df.columns[df.columns.duplicated()].tolist()
    if len(duplicate_cols) == 0:
        results["4_no_duplicate_headers"] = "✓ PASS"
    else:
        results["4_no_duplicate_headers"] = f"✗ FAIL: Duplicates: {duplicate_cols}"
    
    # ===== REQUIRED COLUMNS CHECKS =====
    
    # 5. Required headers present
    missing_required = [col for col in REQUIRED_HEADERS if col not in df.columns]
    if len(missing_required) == 0:
        results["5_required_headers"] = "✓ PASS"
    else:
        results["5_required_headers"] = f"✗ FAIL: Missing {missing_required}"
    
    # 6. Address fields populated
    address_fields = ["Owner Name", "Property Address", "City", "State", "ZIP"]
    address_completeness = []
    for field in address_fields:
        if field in df.columns:
            pct_complete = (df[field].notna().sum() / len(df)) * 100
            address_completeness.append(pct_complete)
    
    if address_completeness:
        avg_completeness = sum(address_completeness) / len(address_completeness)
        if avg_completeness >= 90:
            results["6_address_fields"] = f"✓ PASS ({avg_completeness:.1f}% complete)"
        else:
            results["6_address_fields"] = f"⚠ WARN ({avg_completeness:.1f}% complete)"
    else:
        results["6_address_fields"] = "✗ FAIL: No address fields found"
    
    # ===== DERIVED FIELDS CHECKS =====
    
    derived_fields = ["Equity %", "LTV %", "Loan_Age_Mo", "APS_Score", "APS_Tier", "CCI"]
    
    # 7. Derived fields present
    missing_derived = [col for col in derived_fields if col not in df.columns]
    if len(missing_derived) == 0:
        results["7_derived_fields"] = "✓ PASS"
    else:
        results["7_derived_fields"] = f"✗ FAIL: Missing {missing_derived}"
    
    # 8. Equity % populated
    if "Equity %" in df.columns:
        pct_populated = (df["Equity %"].notna().sum() / len(df)) * 100
        if pct_populated >= 90:
            results["8_equity_populated"] = f"✓ PASS ({pct_populated:.1f}% populated)"
        else:
            results["8_equity_populated"] = f"⚠ WARN ({pct_populated:.1f}% populated)"
    else:
        results["8_equity_populated"] = "✗ FAIL: Column missing"
    
    # 9. LTV % populated
    if "LTV %" in df.columns:
        pct_populated = (df["LTV %"].notna().sum() / len(df)) * 100
        if pct_populated >= 90:
            results["9_ltv_populated"] = f"✓ PASS ({pct_populated:.1f}% populated)"
        else:
            results["9_ltv_populated"] = f"⚠ WARN ({pct_populated:.1f}% populated)"
    else:
        results["9_ltv_populated"] = "✗ FAIL: Column missing"
    
    # 10. APS_Score populated
    if "APS_Score" in df.columns:
        pct_populated = (df["APS_Score"].notna().sum() / len(df)) * 100
        if pct_populated >= 90:
            results["10_score_populated"] = f"✓ PASS ({pct_populated:.1f}% populated)"
        else:
            results["10_score_populated"] = f"⚠ WARN ({pct_populated:.1f}% populated)"
    else:
        results["10_score_populated"] = "✗ FAIL: Column missing"
    
    # ===== SANITY RANGE CHECKS =====
    
    # 11. Equity % in valid range [0, 100]
    if "Equity %" in df.columns:
        valid_equity = df["Equity %"].between(
            cfg["equity_range"][0], 
            cfg["equity_range"][1],
            inclusive='both'
        )
        pct_valid = (valid_equity.sum() / df["Equity %"].notna().sum()) * 100
        
        if pct_valid >= cfg["required_completeness"] * 100:
            results["11_equity_range"] = f"✓ PASS ({pct_valid:.1f}% in range)"
        else:
            results["11_equity_range"] = f"✗ FAIL ({pct_valid:.1f}% in range [0-100])"
    else:
        results["11_equity_range"] = "✗ FAIL: Column missing"
    
    # 12. LTV % in valid range [0, 100]
    if "LTV %" in df.columns:
        valid_ltv = df["LTV %"].between(
            cfg["ltv_range"][0], 
            cfg["ltv_range"][1],
            inclusive='both'
        )
        pct_valid = (valid_ltv.sum() / df["LTV %"].notna().sum()) * 100
        
        if pct_valid >= cfg["required_completeness"] * 100:
            results["12_ltv_range"] = f"✓ PASS ({pct_valid:.1f}% in range)"
        else:
            results["12_ltv_range"] = f"✗ FAIL ({pct_valid:.1f}% in range [0-100])"
    else:
        results["12_ltv_range"] = "✗ FAIL: Column missing"
    
    # 13. Loan Age in valid range [0, 600]
    if "Loan_Age_Mo" in df.columns:
        valid_age = df["Loan_Age_Mo"].between(
            cfg["loan_age_range"][0], 
            cfg["loan_age_range"][1],
            inclusive='both'
        )
        pct_valid = (valid_age.sum() / df["Loan_Age_Mo"].notna().sum()) * 100
        
        if pct_valid >= cfg["required_completeness"] * 100:
            results["13_loan_age_range"] = f"✓ PASS ({pct_valid:.1f}% in range)"
        else:
            results["13_loan_age_range"] = f"✗ FAIL ({pct_valid:.1f}% in range [0-600])"
    else:
        results["13_loan_age_range"] = "✗ FAIL: Column missing"
    
    # ===== DATA CONSISTENCY CHECKS =====
    
    # 14. Equity + LTV approximately equal 100
    if "Equity %" in df.columns and "LTV %" in df.columns:
        combined = df["Equity %"] + df["LTV %"]
        within_tolerance = combined.between(95, 105)  # Allow 5% variance
        pct_valid = (within_tolerance.sum() / combined.notna().sum()) * 100
        
        if pct_valid >= 90:
            results["14_equity_ltv_sum"] = f"✓ PASS ({pct_valid:.1f}% valid)"
        else:
            results["14_equity_ltv_sum"] = f"⚠ WARN ({pct_valid:.1f}% add to ~100)"
    else:
        results["14_equity_ltv_sum"] = "✗ FAIL: Columns missing"
    
    # 15. Tier distribution reasonable
    if "APS_Tier" in df.columns:
        tier_counts = df["APS_Tier"].value_counts()
        has_multiple_tiers = len(tier_counts) > 1
        
        if has_multiple_tiers:
            results["15_tier_distribution"] = f"✓ PASS ({len(tier_counts)} tiers)"
        else:
            results["15_tier_distribution"] = f"⚠ WARN (only {len(tier_counts)} tier)"
    else:
        results["15_tier_distribution"] = "✗ FAIL: Column missing"
    
    # ===== SCORING INTEGRITY CHECKS =====
    
    # 16. Scores in valid range [0, 100]
    if "APS_Score" in df.columns:
        valid_scores = df["APS_Score"].between(0, 100, inclusive='both')
        pct_valid = (valid_scores.sum() / df["APS_Score"].notna().sum()) * 100
        
        if pct_valid >= 95:
            results["16_score_range"] = f"✓ PASS ({pct_valid:.1f}% in [0-100])"
        else:
            results["16_score_range"] = f"✗ FAIL ({pct_valid:.1f}% in valid range)"
    else:
        results["16_score_range"] = "✗ FAIL: Column missing"
    
    # 17. CCI in valid range [0, 1]
    if "CCI" in df.columns:
        valid_cci = df["CCI"].between(0, 1, inclusive='both')
        pct_valid = (valid_cci.sum() / df["CCI"].notna().sum()) * 100
        
        if pct_valid >= 95:
            results["17_cci_range"] = f"✓ PASS ({pct_valid:.1f}% in [0-1])"
        else:
            results["17_cci_range"] = f"✗ FAIL ({pct_valid:.1f}% in valid range)"
    else:
        results["17_cci_range"] = "✗ FAIL: Column missing"
    
    # 18. Overall data quality score
    pass_count = sum(1 for v in results.values() if v.startswith("✓"))
    warn_count = sum(1 for v in results.values() if v.startswith("⚠"))
    fail_count = sum(1 for v in results.values() if v.startswith("✗"))
    
    total_checks = len(results)
    quality_score = (pass_count / total_checks) * 100
    
    if quality_score >= 90:
        results["18_overall_quality"] = f"✓ EXCELLENT ({quality_score:.0f}%)"
    elif quality_score >= 75:
        results["18_overall_quality"] = f"✓ GOOD ({quality_score:.0f}%)"
    elif quality_score >= 60:
        results["18_overall_quality"] = f"⚠ FAIR ({quality_score:.0f}%)"
    else:
        results["18_overall_quality"] = f"✗ POOR ({quality_score:.0f}%)"
    
    return results