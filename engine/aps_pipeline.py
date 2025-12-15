# APS Market Intelligence - Main Processing Pipeline
# Date: 2025-10-20

import sys
import pandas as pd
from pathlib import Path

from aps_config import INPUT_DIR, OUTPUT_DIR, REQUIRED_HEADERS
from engine.aps_normalize import normalize_and_score as normalize_data
from engine.aps_scoring import apply_scoring
from engine.aps_healthcheck import health_check
from engine.aps_render import render_pdf

def main(csv_path: str):
    """
    Main pipeline execution:
    1. Load CSV
    2. Normalize & map headers
    3. Apply scoring calculations
    4. Run health check
    5. Generate PDF report
    6. Save scored CSV
    """
    
    print("=" * 60)
    print("APS Market Intelligence - One-Click Report Generator")
    print("=" * 60)
    print()
    
    # Convert to Path object
    csv_path = Path(csv_path)
    
    if not csv_path.exists():
        print(f"[ERROR] File not found: {csv_path}")
        return 1
    
    # Ensure output directory exists
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # Step 1: Load CSV
    print(f"[1/6] Loading CSV: {csv_path.name}")
    try:
        df = pd.read_csv(csv_path, dtype=str, keep_default_na=False, encoding='utf-8')
        print(f"      Loaded {len(df)} rows, {len(df.columns)} columns")
    except Exception as e:
        print(f"[ERROR] Failed to load CSV: {e}")
        return 1
    
    # Step 2: Normalize headers and data
    print(f"\n[2/6] Normalizing data...")
    try:
        df = normalize_data(df)
        print(f"      Normalization complete")
    except Exception as e:
        print(f"[ERROR] Normalization failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    # Step 3: Apply scoring
    print(f"\n[3/6] Applying APS scoring...")
    try:
        df = apply_scoring(df)
        print(f"      Scoring complete")
    except Exception as e:
        print(f"[ERROR] Scoring failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    # Step 4: Health check
    print(f"\n[4/6] Running 18-point health check...")
    try:
        health_results = health_check(df)
        print("\n" + "=" * 60)
        print("APS 18-Point Health Check Results")
        print("=" * 60)
        for check_name, result in health_results.items():
            # Format check name
            formatted_name = check_name.replace('_', ' ').title()
            print(f"  {formatted_name}: {result}")
        print("=" * 60 + "\n")
    except Exception as e:
        print(f"[ERROR] Health check failed: {e}")
        import traceback
        traceback.print_exc()
        # Continue anyway
    
    # Step 5: Generate PDF report
    print(f"[5/6] Generating PDF report...")
    pdf_filename = csv_path.stem + "_APS_Report.pdf"
    pdf_path = OUTPUT_DIR / pdf_filename
    
    try:
        render_pdf(df, pdf_path)
        print(f"      PDF saved: {pdf_path}")
    except Exception as e:
        print(f"[ERROR] PDF generation failed: {e}")
        import traceback
        traceback.print_exc()
        # Continue to save CSV anyway
    
    # Step 6: Save scored CSV
    print(f"\n[6/6] Saving scored CSV...")
    csv_out_filename = csv_path.stem + "_APS_Scored.csv"
    csv_out_path = OUTPUT_DIR / csv_out_filename
    
    try:
        # Reorder columns - required first, then others
        output_cols = []
        for col in REQUIRED_HEADERS:
            if col in df.columns:
                output_cols.append(col)
        
        # Add any remaining columns
        for col in df.columns:
            if col not in output_cols:
                output_cols.append(col)
        
        df[output_cols].to_csv(csv_out_path, index=False, encoding='utf-8')
        print(f"      CSV saved: {csv_out_path}")
    except Exception as e:
        print(f"[ERROR] CSV save failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    # Success summary
    print("\n" + "=" * 60)
    print("✓ PROCESSING COMPLETE")
    print("=" * 60)
    print(f"\nOutputs saved to: {OUTPUT_DIR}")
    print(f"  • PDF Report: {pdf_filename}")
    print(f"  • Scored CSV: {csv_out_filename}")
    print("\nOpen the PDF to view your market intelligence report!")
    print("=" * 60)
    
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python aps_pipeline.py <path_to_csv>")
        print("\nExample:")
        print("  python aps_pipeline.py ../input/test.csv")
        sys.exit(1)
    
    exit_code = main(sys.argv[1])
    sys.exit(exit_code)