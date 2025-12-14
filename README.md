# ETL Pipeline for RAG Systems

A scalable, production-ready ETL (Extract, Transform, Load) pipeline designed to preprocess documents for Retrieval-Augmented Generation (RAG) systems. This pipeline transforms raw organizational data (PDFs, Excel, CSV, DOCX) into AI-ready, semantically meaningful chunks.

## 🎯 Project Overview

This pipeline addresses three critical challenges in RAG systems:

1. **Structural Noise Removal**: Eliminates headers, footers, page numbers, and boilerplate text
2. **Tabular Data Serialization**: Converts Excel/CSV data into natural language sentences
3. **Scalable Processing**: Parallel processing for high-volume document ingestion

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────┐     ┌────────┐
│  Extract    │ --> │  Transform   │ --> │  Chunk  │ --> │  Load  │
│ (Ingestion) │     │ (Clean/Norm) │     │ (Split) │     │ (Save) │
└─────────────┘     └──────────────┘     └─────────┘     └────────┘
      │                    │                   │              │
   PDFs, Excel        Deduplication      Recursive        JSONL or
   CSV, DOCX          PII Removal        Splitting        Parquet
                      Serialization      w/ Overlap
```

### Pipeline Stages

#### Stage A: Extraction
- **PDF**: Layout-aware text extraction with header/footer filtering
- **Excel/CSV**: Structured data extraction with encoding detection
- **DOCX**: Paragraph-based text extraction

#### Stage B: Processing
- **Global Deduplication**: Removes repetitive template text
- **Noise Reduction**: Regex-based cleaning, whitespace normalization
- **PII Removal**: Redacts emails, phone numbers, SSNs, credit cards
- **Tabular Serialization**: Converts `| Year: 2023 | Rev: 1M |` → `"In the Year 2023, the Revenue was 1M."`

#### Stage C: Chunking
- **Recursive Character Splitting**: Hierarchical splitting by paragraphs → sentences → words
- **Overlap**: 15% sliding window to preserve context
- **Adaptive**: Content-aware chunk sizing based on document type

#### Stage D: Loading
- **JSONL**: Line-delimited JSON for streaming
- **Parquet**: Columnar format for Big Data ecosystems

## 📋 Requirements

- Python 3.8+
- See `requirements.txt` for dependencies

## 🚀 Installation

### 1. Clone/Download the Project

```bash
cd rag_etl_pipeline
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 📁 Project Structure

```
rag_etl_pipeline/
├── config.py           # Configuration settings
├── extractors.py       # File extraction logic
├── processors.py       # Cleaning & transformation
├── chunker.py          # Text segmentation
├── loader.py           # Output serialization
├── pipeline.py         # Main orchestration
├── main.py             # CLI entry point
├── create_samples.py   # Sample data generator
├── requirements.txt    # Dependencies
└── data/
    ├── input/          # Place your documents here
    ├── output/         # Processed data output
    └── temp/           # Temporary files
```

## 🎮 Usage

### Quick Start

1. **Create sample data** (for testing):
```bash
python create_samples.py
```

2. **Run the pipeline** on sample data:
```bash
python main.py --input data/input/samples
```

### Process Your Own Documents

1. **Place your documents** in `data/input/`:
```bash
# Create the directory if it doesn't exist
mkdir -p data/input

# Copy your files
cp /path/to/your/documents/* data/input/
```

2. **Run the pipeline**:
```bash
# Process all files in data/input/
python main.py

# Process specific directory
python main.py --input /path/to/your/docs

# Custom output name
python main.py --output my_processed_data

# Output as Parquet instead of JSONL
python main.py --format parquet
```

### Advanced Usage

```bash
# Disable parallel processing (for debugging)
python main.py --no-parallel

# Set specific number of workers
python main.py --workers 4

# Non-recursive (only current directory)
python main.py --no-recursive

# Disable adaptive chunking
python main.py --no-adaptive

# Verbose logging
python main.py -v

# Combine options
python main.py --input data/input --output results --format parquet --workers 8 -v
```

## ⚙️ Configuration

Edit `config.py` to customize pipeline behavior:

### Key Settings

```python
# Chunking
CHUNK_CONFIG = {
    'chunk_size': 1000,      # Target characters per chunk
    'chunk_overlap': 150,    # Overlap for context preservation
}

# Noise Reduction
NOISE_CONFIG = {
    'repetition_threshold': 0.3,  # Flag text appearing on >30% of pages
    'stop_phrases': ['confidential', 'internal use only', ...]
}

# Excel Serialization
EXCEL_CONFIG = {
    'serialize_as_sentences': True,  # Convert to natural language
    'skip_empty_cells': True,
}

# Output Format
OUTPUT_CONFIG = {
    'format': 'jsonl',  # 'jsonl' or 'parquet'
}
```

## 📊 Output Format

### JSONL Output
Each line is a complete JSON object:

```json
{"text": "In the Year 2023, the Revenue was 250M...", "metadata": {"chunk_id": "financial_data.csv_chunk_0", "source": "data/input/financial_data.csv", "type": "csv"}}
{"text": "Our company has shown significant growth...", "metadata": {"chunk_id": "report.pdf_chunk_0", "source": "data/input/report.pdf", "type": "pdf"}}
```

### Parquet Output
Columnar format with fields:
- `text`: Chunk content
- `chunk_id`: Unique identifier
- `source`: Original file path
- `type`: Document type
- Additional metadata fields

## 🧪 Example Workflow

### 1. Process Financial Data

```bash
# Create sample financial data
python create_samples.py

# Process it
python main.py --input data/input/samples

# Check output
cat data/output/processed_data.jsonl
```

### 2. Batch Process Document Repository

```bash
# Copy documents
cp -r /company/docs/* data/input/

# Process with 8 workers
python main.py --workers 8 --format parquet

# Output will be in data/output/processed_data.parquet
```

### 3. Custom Pipeline Usage (Python)

```python
from pipeline import create_pipeline
from pathlib import Path

# Create pipeline
pipeline = create_pipeline(
    use_adaptive_chunking=True,
    use_multiprocessing=True,
    num_workers=4
)

# Process single file
chunks = pipeline.process_single_file(Path("document.pdf"))

# Process directory
results = pipeline.process_directory(
    input_dir=Path("data/input"),
    output_filename="my_output"
)

# Print summary
results.print_summary()
```

## 🔍 Features Demonstration

### Noise Removal
**Before:**
```
Confidential - Internal Use Only
Page 1 of 10

Revenue increased by 25%

Confidential - Internal Use Only
Page 2 of 10
```

**After:**
```
Revenue increased by 25%
```

### Tabular Serialization
**Before (Excel):**
| Year | Revenue | Profit |
|------|---------|--------|
| 2023 | 250M    | 50M    |

**After:**
```
In this record, the Year is 2023, the Revenue is 250M, the Profit is 50M.
```

### PII Redaction
**Before:**
```
Contact john.doe@company.com or 555-123-4567
```

**After:**
```
Contact [EMAIL_REDACTED] or [PHONE_REDACTED]
```

## 📈 Performance

- **Parallel Processing**: Utilizes all CPU cores for multi-file processing
- **Streaming**: Memory-efficient processing of large files
- **Batch Size**: Configurable batch processing for optimal throughput

Typical performance:
- 1000 PDFs (10MB each): ~15-20 minutes on 8-core machine
- Excel with 10K rows: ~5-10 seconds

## 🐛 Troubleshooting

### "No module named 'fitz'"
```bash
pip install PyMuPDF
```

### "Permission denied" on output directory
```bash
chmod 755 data/output
```

### Out of memory errors
- Reduce `num_workers`
- Process smaller batches
- Use `--no-parallel` flag

### Empty output
- Check input directory has supported files (.pdf, .xlsx, .csv, .docx)
- Use `-v` flag for verbose logging
- Check `pipeline.log` for errors

## 🔬 Testing with Vector Stores (Optional)

```python
from loader import PipelineResults
import chromadb

# Load processed data
results = PipelineResults.load("data/output/processed_data.jsonl")

# Initialize ChromaDB
client = chromadb.Client()
collection = client.create_collection("documents")

# Add chunks
for chunk in results.chunks:
    collection.add(
        documents=[chunk['text']],
        metadatas=[chunk['metadata']],
        ids=[chunk['metadata']['chunk_id']]
    )

# Query
results = collection.query(
    query_texts=["revenue growth"],
    n_results=5
)
```

## 📝 Logging

Logs are written to:
- **Console**: Real-time progress
- **File**: `pipeline.log` with detailed information

## 🤝 Contributing

This is a university project demonstrating ETL concepts for RAG systems. Feel free to extend:
- Add support for new file formats
- Implement custom chunking strategies
- Add preprocessing steps (OCR, table detection, etc.)

## 📚 References

- LangChain Text Splitters: https://python.langchain.com/docs/modules/data_connection/document_transformers/
- RAG Best Practices: https://www.anthropic.com/index/contextual-retrieval
- PyMuPDF Documentation: https://pymupdf.readthedocs.io/

## 📄 License

Educational/University Project - Free to use and modify

## 🎓 Academic Context

This project demonstrates:
- Big Data ETL principles
- Document processing pipelines
- Parallel computing concepts
- Data serialization formats
- AI/ML data preprocessing
- Production-grade software architecture

---

**Questions?** Check the logs in `pipeline.log` or use `-v` flag for verbose output.
