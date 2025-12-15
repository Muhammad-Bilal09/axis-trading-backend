# APS Market Intelligence - PDF Report Generation
# Date: 2025-10-20

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.patches as mpatches

from aps_config import (
    ASSETS_DIR, BRAND_COLORS, PDF_CONFIG, COMPANY_NAME, 
    TAGLINE, SUBTITLE, LOGO_FILE
)

def create_cover_page(pdf, df, filename):
    """Page 1: Cover Page with KPIs"""
    fig, ax = plt.subplots(figsize=(8.5, 11))
    ax.axis('off')
    
    # Add logo if exists
    logo_path = ASSETS_DIR / LOGO_FILE
    if logo_path.exists():
        try:
            from PIL import Image
            logo = Image.open(logo_path)
            ax_logo = fig.add_axes([0.35, 0.85, 0.3, 0.1])
            ax_logo.imshow(logo)
            ax_logo.axis('off')
        except:
            pass
    
    # Title section
    ax.text(0.5, 0.78, COMPANY_NAME, 
            ha='center', fontsize=24, weight='bold', 
            color=BRAND_COLORS['teal'])
    
    ax.text(0.5, 0.74, TAGLINE,
            ha='center', fontsize=12, style='italic',
            color=BRAND_COLORS['gray'])
    
    ax.text(0.5, 0.70, SUBTITLE,
            ha='center', fontsize=10,
            color=BRAND_COLORS['gray'])
    
    ax.text(0.5, 0.65, f"Market Intelligence Report",
            ha='center', fontsize=18, weight='bold',
            color=BRAND_COLORS['dark'])
    
    ax.text(0.5, 0.62, f"Dataset: {filename}",
            ha='center', fontsize=11,
            color=BRAND_COLORS['gray'])
    
    ax.text(0.5, 0.59, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}",
            ha='center', fontsize=10,
            color=BRAND_COLORS['gray'])
    
    # KPI Section
    ax.text(0.5, 0.52, "Key Performance Indicators",
            ha='center', fontsize=16, weight='bold',
            color=BRAND_COLORS['dark'])
    
    # Calculate KPIs
    total_records = len(df)
    median_equity = df['Equity %'].median()
    median_ltv = df['LTV %'].median()
    median_loan_age = df['Loan_Age_Mo'].median()
    median_score = df['APS_Score'].median()
    
    # Tier distribution
    tier_dist = df['APS_Tier'].value_counts()
    platinum_pct = (tier_dist.get('Platinum', 0) / total_records) * 100
    
    # KPI Table
    kpis = [
        ("Total Records", f"{total_records:,}"),
        ("Median Equity %", f"{median_equity:.1f}%"),
        ("Median LTV %", f"{median_ltv:.1f}%"),
        ("Median Loan Age (Mo)", f"{median_loan_age:.0f}"),
        ("Median APS Score", f"{median_score:.1f}"),
        ("Platinum Tier %", f"{platinum_pct:.1f}%"),
    ]
    
    y_pos = 0.45
    for label, value in kpis:
        ax.text(0.25, y_pos, label, fontsize=11, color=BRAND_COLORS['gray'])
        ax.text(0.75, y_pos, value, fontsize=11, weight='bold', 
                ha='right', color=BRAND_COLORS['dark'])
        y_pos -= 0.04
    
    # Footer
    ax.text(0.5, 0.05, "Powered by Axis AI Intelligence™",
            ha='center', fontsize=9, style='italic',
            color=BRAND_COLORS['gray'])
    
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()

def create_tier_distribution_page(pdf, df):
    """Page 2: Tier Distribution & Churn Triangle"""
    fig = plt.figure(figsize=(8.5, 11))
    
    # Title
    fig.text(0.5, 0.95, "APS Tier Distribution & Market Churn Analysis",
             ha='center', fontsize=16, weight='bold')
    
    # Tier Pie Chart
    ax1 = fig.add_subplot(2, 1, 1)
    tier_counts = df['APS_Tier'].value_counts()
    
    colors = [BRAND_COLORS['teal'], BRAND_COLORS['yellow'], 
              BRAND_COLORS['red'], BRAND_COLORS['gray']]
    
    ax1.pie(tier_counts.values, labels=tier_counts.index, autopct='%1.1f%%',
            colors=colors[:len(tier_counts)], startangle=90)
    ax1.set_title("APS Tier Distribution", fontsize=14, weight='bold', pad=20)
    
    # Churn Triangle (Score vs Loan Age scatter)
    ax2 = fig.add_subplot(2, 1, 2)
    
    # Create scatter plot with tier colors
    tier_color_map = {
        'Platinum': BRAND_COLORS['teal'],
        'Gold': BRAND_COLORS['yellow'],
        'Silver': BRAND_COLORS['gray'],
        'Nurture': BRAND_COLORS['red']
    }
    
    for tier in df['APS_Tier'].unique():
        tier_data = df[df['APS_Tier'] == tier]
        ax2.scatter(tier_data['Loan_Age_Mo'], tier_data['APS_Score'],
                   c=tier_color_map.get(tier, BRAND_COLORS['gray']),
                   label=tier, alpha=0.6, s=30)
    
    ax2.set_xlabel('Loan Age (Months)', fontsize=11)
    ax2.set_ylabel('APS Score', fontsize=11)
    ax2.set_title('Predictive Churn Curve - Market Velocity Index', 
                  fontsize=14, weight='bold', pad=15)
    ax2.legend(loc='best')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    pdf.savefig(fig)
    plt.close()

def create_zip_breakdown_page(pdf, df):
    """Page 3: ZIP-Level Breakdown"""
    fig, ax = plt.subplots(figsize=(8.5, 11))
    ax.axis('off')
    
    fig.text(0.5, 0.95, "ZIP Code Market Breakdown",
             ha='center', fontsize=16, weight='bold')
    
    # Group by ZIP
    if 'ZIP' in df.columns:
        zip_groups = df.groupby('ZIP').agg({
            'APS_Score': 'median',
            'Equity %': 'median',
            'LTV %': 'median',
            'Owner Name': 'count'
        }).round(1)
        
        zip_groups = zip_groups.rename(columns={'Owner Name': 'Count'})
        zip_groups = zip_groups.sort_values('APS_Score', ascending=False).head(20)
        
        # Add Tier 1 count
        tier1_counts = df[df['APS_Tier'] == 'Platinum'].groupby('ZIP').size()
        zip_groups['Tier1_Count'] = zip_groups.index.map(tier1_counts).fillna(0).astype(int)
        
        # Create table
        cell_text = []
        for idx, row in zip_groups.iterrows():
            cell_text.append([
                idx,
                f"{row['Count']:.0f}",
                f"{row['APS_Score']:.1f}",
                f"{row['Equity %']:.1f}%",
                f"{row['LTV %']:.1f}%",
                f"{row['Tier1_Count']:.0f}"
            ])
        
        table = ax.table(cellText=cell_text,
                        colLabels=['ZIP', 'Records', 'Median Score', 'Median Equity', 'Median LTV', 'Tier 1'],
                        cellLoc='center',
                        loc='center',
                        bbox=[0.1, 0.3, 0.8, 0.6])
        
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        table.scale(1, 1.5)
        
        # Style header
        for i in range(6):
            table[(0, i)].set_facecolor(BRAND_COLORS['teal'])
            table[(0, i)].set_text_props(weight='bold', color='white')
    
    else:
        ax.text(0.5, 0.5, "ZIP data not available",
                ha='center', fontsize=12, color=BRAND_COLORS['gray'])
    
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()

def create_heatmap_page(pdf, df):
    """Page 4: Equity Heat Map"""
    fig, ax = plt.subplots(figsize=(8.5, 11))
    
    fig.text(0.5, 0.95, "Equity on the Move - Market Heat Map",
             ha='center', fontsize=16, weight='bold')
    
    # Create binned equity scatter plot as heatmap alternative
    ax.scatter(df['Loan_Age_Mo'], df['Equity %'], 
              c=df['APS_Score'], cmap='RdYlGn',
              s=50, alpha=0.6, edgecolors='none')
    
    ax.set_xlabel('Loan Age (Months)', fontsize=12)
    ax.set_ylabel('Equity %', fontsize=12)
    ax.set_title('Equity Distribution by Loan Maturity', fontsize=14, weight='bold', pad=15)
    
    cbar = plt.colorbar(ax.collections[0], ax=ax)
    cbar.set_label('APS Score', fontsize=11)
    
    ax.grid(True, alpha=0.3)
    
    # Legend
    legend_elements = [
        mpatches.Patch(color=BRAND_COLORS['teal'], label='High Score (>70)'),
        mpatches.Patch(color=BRAND_COLORS['yellow'], label='Medium Score (50-70)'),
        mpatches.Patch(color=BRAND_COLORS['red'], label='Low Score (<50)')
    ]
    ax.legend(handles=legend_elements, loc='upper right')
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.93])
    pdf.savefig(fig)
    plt.close()

def create_leaderboard_page(pdf, df):
    """Page 5: Top Opportunities Leaderboard"""
    fig, ax = plt.subplots(figsize=(8.5, 11))
    ax.axis('off')
    
    fig.text(0.5, 0.95, "Top Opportunities - APS Leaderboard",
             ha='center', fontsize=16, weight='bold')
    
    # Get top 15 by APS Score
    top_records = df.nlargest(15, 'APS_Score')[
        ['Property Address', 'City', 'APS_Score', 'Equity %', 'Loan_Age_Mo', 'APS_Tier']
    ].copy()
    
    # Truncate address for display
    top_records['Property Address'] = top_records['Property Address'].str[:30]
    
    cell_text = []
    for idx, row in top_records.iterrows():
        cell_text.append([
            row['Property Address'],
            row['City'],
            f"{row['APS_Score']:.1f}",
            f"{row['Equity %']:.1f}%",
            f"{row['Loan_Age_Mo']:.0f}",
            row['APS_Tier']
        ])
    
    table = ax.table(cellText=cell_text,
                    colLabels=['Address', 'City', 'Score', 'Equity', 'Age(Mo)', 'Tier'],
                    cellLoc='left',
                    loc='center',
                    bbox=[0.05, 0.2, 0.9, 0.7])
    
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.8)
    
    # Style header
    for i in range(6):
        table[(0, i)].set_facecolor(BRAND_COLORS['teal'])
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()

def create_methodology_page(pdf):
    """Page 6: Scoring Methodology"""
    fig, ax = plt.subplots(figsize=(8.5, 11))
    ax.axis('off')
    
    fig.text(0.5, 0.95, "APS Scoring Methodology",
             ha='center', fontsize=16, weight='bold')
    
    methodology_text = """
    APS Score v2.0 Formula:
    
    Score = 0.4 × Equity% + 0.3 × (100 - LTV%) + 30 × (Loan_Age_Mo / 60)
    
    Components:
    • Equity Component (40%): Higher equity = higher score
    • Inverse LTV Component (30%): Lower LTV = higher score  
    • Loan Age Component (30%): Older loans = higher refinance probability
    
    APS Tier Classification:
    • Platinum (Tier 1): Score ≥ 80
    • Gold (Tier 2): Score 60-79
    • Silver (Tier 3): Score 40-59
    • Nurture (Tier 4): Score < 40
    
    CCI (Customer Conversion Index):
    
    CCI = 0.6 × (Score/100) + 0.4 × (Loan_Age_Mo/60)
    
    Range: 0-1.0 (higher = better conversion probability)
    
    Data Quality Standards:
    • 18-point health check validation
    • Cross-source median variance testing (±10%)
    • Logical consistency scoring (LTV vs Equity vs Age)
    • Completeness checks (≥95% valid records)
    
    Predictive Insights:
    • Identifies refinance-ready homeowners
    • Prioritizes high-equity, mature loans
    • Maps market velocity and churn patterns
    • Enables targeted lender conversion strategies
    """
    
    ax.text(0.1, 0.85, methodology_text,
            fontsize=10, verticalalignment='top',
            family='monospace',
            color=BRAND_COLORS['dark'])
    
    # Footer
    fig.text(0.5, 0.05, "© 2025 Axis Property Solutions - Powered by Axis AI Intelligence™",
             ha='center', fontsize=8, style='italic',
             color=BRAND_COLORS['gray'])
    
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()

def create_sample_data_page(pdf, df):
    """Page 7: Sample Data Preview"""
    fig, ax = plt.subplots(figsize=(8.5, 11))
    ax.axis('off')
    
    fig.text(0.5, 0.95, "Sample Data Preview",
             ha='center', fontsize=16, weight='bold')
    
    # Get sample records
    sample = df.head(12)[
        ['Property Address', 'City', 'State', 'LTV %', 'Equity %', 'Loan_Age_Mo', 'APS_Score', 'APS_Tier']
    ].copy()
    
    # Truncate address
    sample['Property Address'] = sample['Property Address'].str[:25]
    
    cell_text = []
    for idx, row in sample.iterrows():
        cell_text.append([
            row['Property Address'],
            row['City'],
            row['State'],
            f"{row['LTV %']:.1f}",
            f"{row['Equity %']:.1f}",
            f"{row['Loan_Age_Mo']:.0f}",
            f"{row['APS_Score']:.1f}",
            row['APS_Tier']
        ])
    
    table = ax.table(cellText=cell_text,
                    colLabels=['Address', 'City', 'ST', 'LTV%', 'Eq%', 'Age', 'Score', 'Tier'],
                    cellLoc='left',
                    loc='center',
                    bbox=[0.05, 0.15, 0.9, 0.75])
    
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 2)
    
    # Style header
    for i in range(8):
        table[(0, i)].set_facecolor(BRAND_COLORS['teal'])
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    pdf.savefig(fig, bbox_inches='tight')
    plt.close()

def render_pdf(df: pd.DataFrame, output_path: Path):
    """
    Generate complete 7-page PDF report
    """
    print(f"[Render] Generating PDF: {output_path}")
    
    filename = output_path.stem
    
    with PdfPages(output_path) as pdf:
        # Page 1: Cover + KPIs
        create_cover_page(pdf, df, filename)
        print("  [✓] Page 1: Cover + KPIs")
        
        # Page 2: Tier Distribution + Churn Triangle
        create_tier_distribution_page(pdf, df)
        print("  [✓] Page 2: Tier Distribution + Churn")
        
        # Page 3: ZIP Breakdown
        create_zip_breakdown_page(pdf, df)
        print("  [✓] Page 3: ZIP Breakdown")
        
        # Page 4: Heat Map
        create_heatmap_page(pdf, df)
        print("  [✓] Page 4: Equity Heat Map")
        
        # Page 5: Leaderboard
        create_leaderboard_page(pdf, df)
        print("  [✓] Page 5: Top Opportunities")
        
        # Page 6: Methodology
        create_methodology_page(pdf)
        print("  [✓] Page 6: Methodology")
        
        # Page 7: Sample Data
        create_sample_data_page(pdf, df)
        print("  [✓] Page 7: Sample Data")
    
    print(f"[Render] PDF complete: {output_path}")