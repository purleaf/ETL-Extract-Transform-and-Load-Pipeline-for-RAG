# HOW TO RUN THE ETL PIPELINE - Complete Guide

## 🎯 Three Ways to Run

### Method 1: Automated Setup (Recommended for Linux/Mac)

```bash
# Make the setup script executable
chmod +x setup.sh

# Run it
./setup.sh
```

This will:
- ✅ Check Python installation
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Create directory structure
- ✅ Generate sample data
- ✅ Run a test to verify everything works

**After setup completes**, you can immediately use:
```bash
source venv/bin/activate  # Activate environment
python main.py            # Run pipeline
```

---

### Method 2: Manual Setup (All Platforms)

#### Step 1: Install Python
Make sure you have Python 3.8+ installed:
```bash
python --version
# or
python3 --version
```

If not installed, download from: https://www.python.org/downloads/

#### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate

# On Windows (Command Prompt):
venv\Scripts\activate.bat

# On Windows (PowerShell):
venv\Scripts\Activate.ps1
```

You should see `(venv)` in your terminal prompt.

#### Step 3: Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- pandas, numpy (data processing)
- PyMuPDF (PDF handling)
- python-docx, openpyxl (document handling)
- langchain (text splitting)
- chromadb, faiss (optional - for testing)

#### Step 4: Create Sample Data
```bash
python create_samples.py
```

This creates test files in `data/input/samples/`

#### Step 5: Run the Pipeline
```bash
python main.py --input data/input/samples
```

---

### Method 3: Docker (Advanced)

Create a `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python create_samples.py

CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t etl-pipeline .
docker run -v $(pwd)/data:/app/data etl-pipeline
```

---

## 📝 Common Usage Scenarios

### Scenario 1: First-Time User (Testing)
```bash
# 1. Setup
pip install -r requirements.txt

# 2. Generate test data
python create_samples.py

# 3. Run pipeline
python main.py --input data/input/samples

# 4. Check results
cat data/output/processed_data.jsonl
```

### Scenario 2: Process Your Documents
```bash
# 1. Place your files in input directory
mkdir -p data/input/my_docs
cp /path/to/your/files/* data/input/my_docs/

# 2. Run pipeline
python main.py --input data/input/my_docs --output my_results

# 3. Results will be in:
# data/output/my_results.jsonl
```

### Scenario 3: Large-Scale Processing
```bash
# Use all CPU cores for parallel processing
python main.py \
    --input /path/to/large/dataset \
    --output large_dataset_processed \
    --workers 8 \
    --format parquet \
    -v
```

### Scenario 4: Debug Mode
```bash
# Single-threaded for easier debugging
python main.py \
    --input data/input/samples \
    --no-parallel \
    -v
```

---

## 🔧 Command Line Options

```bash
python main.py [OPTIONS]

Options:
  -i, --input DIR        Input directory (default: data/input)
  -o, --output NAME      Output filename (default: processed_data)
  --format FORMAT        Output format: jsonl or parquet (default: jsonl)
  --no-parallel          Disable parallel processing
  --workers N            Number of worker processes (default: auto)
  --no-recursive         Don't search subdirectories
  --no-adaptive          Disable adaptive chunking
  -v, --verbose          Enable verbose logging
  -h, --help            Show help message
```

### Examples:
```bash
# Basic run
python main.py

# Custom input/output
python main.py -i /docs -o results

# Parquet format
python main.py --format parquet

# Single-threaded with verbose logging
python main.py --no-parallel -v

# 4 workers, parquet output
python main.py --workers 4 --format parquet
```

---

## 📂 File Organization

Before running:
```
rag_etl_pipeline/
├── main.py              ← Run this
├── requirements.txt     ← Install dependencies from this
└── data/
    └── input/          ← Put your files here
```

After running:
```
rag_etl_pipeline/
├── data/
│   ├── input/          ← Your original files
│   ├── output/         ← Processed results here ✅
│   └── temp/           ← Temporary files
├── pipeline.log        ← Detailed logs
└── venv/               ← Virtual environment
```

---

## ✅ Verification Steps

After running the pipeline, verify it worked:

### 1. Check the output file exists
```bash
ls -lh data/output/
```

You should see a `.jsonl` or `.parquet` file.

### 2. Inspect the content
```bash
# For JSONL
head data/output/processed_data.jsonl

# For Parquet
python -c "import pandas as pd; print(pd.read_parquet('data/output/processed_data.parquet').head())"
```

### 3. Check the logs
```bash
tail -50 pipeline.log
```

Look for:
- `✅ Files processed: X`
- `✅ Chunks created: Y`
- `✅ Results saved to: ...`

---

## 🐛 Troubleshooting Guide

### Problem: "ModuleNotFoundError: No module named 'X'"

**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: "Permission denied"

**Solution:**
```bash
# Give execute permission (Linux/Mac)
chmod +x setup.sh

# Or create directories manually
mkdir -p data/input data/output data/temp
```

### Problem: "No files found to process"

**Solution:**
```bash
# Check input directory
ls data/input/

# Generate sample data
python create_samples.py

# Verify supported formats
# Supported: .pdf, .xlsx, .xls, .csv, .docx
```

### Problem: Pipeline runs but output is empty

**Solution:**
```bash
# Run with verbose logging
python main.py -v

# Check the log file
cat pipeline.log

# Verify your files are supported formats
```

### Problem: "Out of memory"

**Solution:**
```bash
# Reduce number of workers
python main.py --workers 2

# Or disable parallel processing
python main.py --no-parallel
```

---

## 🚀 Performance Tips

### For Large Datasets (1000+ files)

1. **Use parallel processing:**
   ```bash
   python main.py --workers 8
   ```

2. **Use Parquet format** (better compression):
   ```bash
   python main.py --format parquet
   ```

3. **Process in batches:**
   ```bash
   # Process folder 1
   python main.py --input data/batch1 --output batch1_results
   
   # Process folder 2
   python main.py --input data/batch2 --output batch2_results
   ```

### For Small Files (< 100 files)

```bash
# Sequential is fine, easier to debug
python main.py --no-parallel
```

---

## 📊 Understanding the Output

### JSONL Output Format
Each line is a complete JSON object representing one chunk:

```json
{
  "text": "In this record, the Year is 2023, the Revenue is 250M...",
  "metadata": {
    "chunk_id": "financial_data.csv_chunk_0",
    "chunk_index": 0,
    "total_chunks": 5,
    "source": "data/input/financial_data.csv",
    "type": "csv",
    "chunk_size": 234
  }
}
```

### Using the Output with RAG

```python
import json

# Load chunks
chunks = []
with open('data/output/processed_data.jsonl', 'r') as f:
    for line in f:
        chunks.append(json.loads(line))

# Use with your vector database
for chunk in chunks:
    vector_db.add(
        text=chunk['text'],
        metadata=chunk['metadata']
    )
```

---

## 📚 Next Steps

1. ✅ Run the basic pipeline
2. 📖 Read [README.md](README.md) for detailed documentation
3. 🧪 Try [examples.py](examples.py) for advanced usage
4. ⚙️ Customize [config.py](config.py) for your needs
5. 🔗 Integrate with your RAG system

---

## 🆘 Getting Help

1. **Check logs:** `cat pipeline.log`
2. **Verbose mode:** `python main.py -v`
3. **Run examples:** `python examples.py`
4. **Read docs:** `cat README.md`

---

## ✨ You're All Set!

The pipeline is ready to process your documents. Start with the sample data, then move to your own files.

**Quick Start:**
```bash
python create_samples.py   # Generate test data
python main.py            # Process it
cat data/output/processed_data.jsonl  # See results
```

Happy processing! 🚀
