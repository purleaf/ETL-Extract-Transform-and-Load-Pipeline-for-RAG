"""
Test Script - Demonstrates pipeline functionality with sample data
"""
import logging
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_sample_data():
    """Create sample files for testing the pipeline"""
    
    # Create sample directory structure
    sample_dir = Path("data/input/samples")
    sample_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info("Creating sample data files...")
    
    # 1. Create sample CSV
    csv_data = {
        'Year': [2020, 2021, 2022, 2023],
        'Revenue (Millions)': [100, 150, 200, 250],
        'Profit (Millions)': [10, 20, 35, 50],
        'Employees': [500, 600, 750, 900]
    }
    csv_path = sample_dir / "financial_data.csv"
    pd.DataFrame(csv_data).to_csv(csv_path, index=False)
    logger.info(f"Created: {csv_path}")
    
    # 2. Create sample Excel with multiple sheets
    excel_path = sample_dir / "quarterly_report.xlsx"
    with pd.ExcelWriter(excel_path) as writer:
        # Q1 Data
        q1_data = {
            'Product': ['Widget A', 'Widget B', 'Widget C'],
            'Sales': [10000, 15000, 8000],
            'Cost': [6000, 9000, 5000]
        }
        pd.DataFrame(q1_data).to_excel(writer, sheet_name='Q1', index=False)
        
        # Q2 Data
        q2_data = {
            'Product': ['Widget A', 'Widget B', 'Widget C'],
            'Sales': [12000, 16000, 9000],
            'Cost': [6500, 9500, 5200]
        }
        pd.DataFrame(q2_data).to_excel(writer, sheet_name='Q2', index=False)
    
    logger.info(f"Created: {excel_path}")
    
    # 3. Create sample text file to simulate PDF content
    text_content = """
    # Annual Report 2023
    
    This is a sample document for testing the ETL pipeline.
    
    ## Executive Summary
    
    Our company has shown significant growth over the past year.
    Revenue increased by 25% compared to the previous year.
    
    Confidential - Internal Use Only
    Page 1 of 10
    
    ## Financial Performance
    
    The financial results demonstrate strong performance across all divisions.
    Key metrics include:
    - Revenue: $250 million
    - Profit margin: 20%
    - Employee satisfaction: 85%
    
    For more information, contact john.doe@company.com or call 555-123-4567.
    
    Confidential - Internal Use Only
    Page 2 of 10
    
    ## Future Outlook
    
    We expect continued growth in the coming year based on market trends
    and our strategic initiatives.
    
    Confidential - Internal Use Only
    Page 3 of 10
    """
    
    txt_path = sample_dir / "sample_report.txt"
    with open(txt_path, 'w') as f:
        f.write(text_content)
    logger.info(f"Created: {txt_path}")
    
    logger.info(f"\nSample files created in: {sample_dir}")
    logger.info("You can now run the pipeline with: python main.py --input data/input/samples")
    
    return sample_dir


if __name__ == "__main__":
    create_sample_data()
