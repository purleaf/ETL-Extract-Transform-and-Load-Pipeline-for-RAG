"""
Configuration file for ETL Pipeline
Contains all configurable parameters for the pipeline
"""
import os
from pathlib import Path

# Project Paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
INPUT_DIR = DATA_DIR / "input"
OUTPUT_DIR = DATA_DIR / "output"
TEMP_DIR = DATA_DIR / "temp"

# Ensure directories exist
for directory in [DATA_DIR, INPUT_DIR, OUTPUT_DIR, TEMP_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Supported File Formats
SUPPORTED_FORMATS = {
    'pdf': ['.pdf'],
    'excel': ['.xlsx', '.xls'],
    'csv': ['.csv'],
    'docx': ['.docx']
}

# PDF Processing Configuration
PDF_CONFIG = {
    'extract_images': False,
    'min_text_length': 10,  # Minimum characters to consider a text block valid
    'page_margin_threshold': 50,  # Pixels to ignore for header/footer detection
}

# Noise Reduction Configuration
NOISE_CONFIG = {
    'repetition_threshold': 0.3,  # If text appears on >30% of pages, flag as template
    'min_word_length': 2,  # Minimum word length to keep
    'stop_phrases': [
        'confidential',
        'internal use only',
        'page',
        'all rights reserved',
        'copyright',
        'draft',
        'do not distribute'
    ],
}

# PII Patterns (for removal)
PII_PATTERNS = {
    'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    'phone': r'\b(?:\+?1[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
    'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
    'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'
}

# Text Chunking Configuration
CHUNK_CONFIG = {
    'chunk_size': 1000,  # Target characters per chunk
    'chunk_overlap': 150,  # 15% overlap for context preservation
    'separators': ['\n\n', '\n', '. ', ' ', ''],  # Hierarchical splitting
}

# Excel Serialization Configuration
EXCEL_CONFIG = {
    'max_rows_per_chunk': 100,  # Maximum rows to process in one chunk
    'serialize_as_sentences': True,
    'include_column_names': True,
    'skip_empty_cells': True,
}

# Parallel Processing Configuration
PARALLEL_CONFIG = {
    'use_multiprocessing': True,
    'num_workers': None,  # None = auto-detect CPU count
    'batch_size': 10,  # Files per batch
}

# Output Configuration
OUTPUT_CONFIG = {
    'format': 'jsonl',  # 'jsonl' or 'parquet'
    'include_metadata': True,
    'compression': None,  # 'gzip' for JSONL, 'snappy' for Parquet
}

# Logging Configuration
LOGGING_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': PROJECT_ROOT / 'pipeline.log'
}

LLM_CONFIG = {
    'provider': 'openai',
    'model': 'gpt-5-nano',
    'api_key': os.getenv('OPENAI_API_KEY', ''), 
    'temperature': 0.3,
    'max_tokens': 500,
}
