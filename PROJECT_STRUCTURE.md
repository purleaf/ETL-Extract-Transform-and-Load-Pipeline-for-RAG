# ETL Pipeline for RAG - Project Structure

## 📁 Complete File Structure

```
rag_etl_pipeline/
│
├── 📄 Core Pipeline Modules
│   ├── config.py              # Configuration settings
│   ├── extractors.py          # Stage A: File extraction logic
│   ├── processors.py          # Stage B: Cleaning & transformation
│   ├── chunker.py             # Stage C: Text segmentation
│   ├── loader.py              # Stage D: Output serialization
│   ├── pipeline.py            # Main ETL orchestration
│   └── main.py                # CLI entry point
│
├── 🛠️ Utilities & Helpers
│   ├── create_samples.py      # Generate sample test data
│   ├── examples.py            # Advanced usage examples
│   └── setup.sh               # Automated setup script
│
├── 📚 Documentation
│   ├── README.md              # Complete documentation
│   ├── QUICKSTART.md          # 5-minute quick start
│   ├── HOW_TO_RUN.md          # Detailed running instructions
│   └── PROJECT_STRUCTURE.md   # This file
│
├── 📦 Dependencies
│   └── requirements.txt       # Python package dependencies
│
├── 📂 Data Directories (created at runtime)
│   └── data/
│       ├── input/            # Place your documents here
│       ├── output/           # Processed results appear here
│       └── temp/             # Temporary processing files
│
├── 📝 Runtime Files (created when running)
│   ├── pipeline.log          # Detailed execution logs
│   └── venv/                 # Python virtual environment
│
└── 🎓 University Project Context
    └── Implements the architecture described in the assignment
```

## 🏗️ Module Breakdown

### config.py (Configuration Hub)
- All configurable parameters in one place
- Chunk sizes, overlap settings
- Noise reduction rules
- PII patterns
- Output formats
- Parallel processing settings

**Key Configurations:**
- `CHUNK_CONFIG`: Text chunking parameters
- `NOISE_CONFIG`: Noise removal settings
- `EXCEL_CONFIG`: Tabular serialization options
- `OUTPUT_CONFIG`: Output format selection

### extractors.py (Stage A: Ingestion)
Handles multi-format file extraction:

**Classes:**
- `PDFExtractor`: Layout-aware PDF text extraction
- `ExcelExtractor`: Multi-sheet Excel processing
- `CSVExtractor`: CSV with encoding detection
- `DOCXExtractor`: Word document processing
- `ExtractorFactory`: Automatic extractor selection

**Key Features:**
- Header/footer detection in PDFs
- Encoding auto-detection for CSVs
- Multi-sheet Excel support

### processors.py (Stage B: Transformation)
Implements cleaning and serialization:

**Classes:**
- `TextCleaner`: Noise reduction and normalization
- `TabularSerializer`: Excel → Natural language conversion
- `DocumentProcessor`: Main orchestration

**Key Features:**
- Global template deduplication
- PII removal (email, phone, SSN, credit cards)
- Regex-based noise cleaning
- Row-to-sentence serialization

### chunker.py (Stage C: Segmentation)
Smart text chunking with context preservation:

**Classes:**
- `SemanticChunker`: Recursive character splitting
- `AdaptiveChunker`: Content-aware chunk sizing

**Key Features:**
- Hierarchical splitting (paragraphs → sentences → words)
- Sliding window overlap (15%)
- LangChain integration
- Content-type adaptation

### loader.py (Stage D: Output)
Serializes processed data:

**Classes:**
- `JSONLLoader`: Line-delimited JSON output
- `ParquetLoader`: Columnar format output
- `LoaderFactory`: Format selection
- `PipelineResults`: Results container with utilities

**Key Features:**
- JSONL for streaming
- Parquet for Big Data
- Metadata flattening
- Statistics generation

### pipeline.py (Orchestration)
Main ETL coordinator:

**Classes:**
- `ETLPipeline`: End-to-end pipeline orchestration

**Key Features:**
- Sequential and parallel processing
- Progress tracking
- Error handling
- Batch processing
- Directory traversal

### main.py (Entry Point)
Command-line interface:

**Features:**
- Argument parsing
- Logging configuration
- Pipeline initialization
- User-friendly error messages

## 🔄 Data Flow

```
Input Files (data/input/)
         ↓
    [EXTRACT]
    - PDFExtractor
    - ExcelExtractor
    - CSVExtractor
    - DOCXExtractor
         ↓
   [TRANSFORM]
    - Remove noise
    - Deduplicate
    - Remove PII
    - Serialize tables
         ↓
     [CHUNK]
    - Recursive split
    - Add overlap
    - Generate IDs
         ↓
     [LOAD]
    - Format conversion
    - Add metadata
    - Save to disk
         ↓
Output Files (data/output/)
```

## 🎯 Key Design Patterns

### 1. Factory Pattern
- `ExtractorFactory`: Creates appropriate extractor
- `LoaderFactory`: Creates appropriate loader

### 2. Strategy Pattern
- Different chunking strategies (Semantic vs Adaptive)
- Different serialization approaches

### 3. Pipeline Pattern
- Sequential stages with clear interfaces
- Each stage can be tested independently

### 4. Single Responsibility
- Each module has one clear purpose
- Easy to modify and extend

## 🧪 Testing Strategy

### Unit Testing (potential additions)
```python
# test_extractors.py
def test_pdf_extraction():
    extractor = PDFExtractor()
    result = extractor.extract(Path("test.pdf"))
    assert 'text' in result
    assert 'metadata' in result

# test_processors.py
def test_noise_removal():
    cleaner = TextCleaner()
    text = "Page 1\nActual content\nPage 2"
    cleaned = cleaner.clean_text(text)
    assert "Page" not in cleaned
```

### Integration Testing
```bash
# Run pipeline on sample data
python main.py --input data/input/samples
# Verify output exists and is valid
```

## 🔧 Extension Points

### Adding New File Formats
1. Create new extractor class inheriting from `BaseExtractor`
2. Implement `extract()` method
3. Add to `ExtractorFactory`
4. Update `SUPPORTED_FORMATS` in config

### Custom Processing Steps
1. Add methods to `TextCleaner` or `DocumentProcessor`
2. Call from `process()` method
3. Update configuration if needed

### New Output Formats
1. Create new loader class inheriting from `DataLoader`
2. Implement `save()` method
3. Add to `LoaderFactory`

## 📊 Performance Characteristics

### Memory Usage
- Streaming processing keeps memory low
- Parallel processing uses multiple workers
- Each worker processes one file at a time

### Time Complexity
- O(n) for number of files
- O(m) for file size
- Parallel processing: ~O(n/w) where w = workers

### Bottlenecks
- PDF extraction (PyMuPDF)
- Excel parsing (pandas)
- Disk I/O for output

## 🎓 Academic Concepts Demonstrated

1. **ETL Architecture**: Classic Extract-Transform-Load pattern
2. **Parallel Computing**: Multiprocessing for scalability
3. **Data Serialization**: JSONL vs Parquet tradeoffs
4. **Text Processing**: NLP preprocessing techniques
5. **Software Engineering**: Modular design, factory patterns
6. **Big Data Concepts**: Chunking, streaming, batching

## 🚀 Production Considerations

### Current Implementation
- ✅ Modular and testable
- ✅ Configurable
- ✅ Error handling
- ✅ Logging
- ✅ Progress tracking

### Potential Enhancements
- ⭐ Add retry logic for failed files
- ⭐ Implement checkpointing for resume
- ⭐ Add schema validation
- ⭐ Integrate with cloud storage (S3, GCS)
- ⭐ Add monitoring/metrics
- ⭐ Containerize with Docker
- ⭐ Add unit tests
- ⭐ API endpoint wrapper

## 📚 Learning Outcomes

By studying and using this project, you'll understand:

1. **ETL Design**: How to structure data pipelines
2. **Document Processing**: Handling multiple file formats
3. **Text Preprocessing**: Cleaning and normalization
4. **Parallel Processing**: Using Python multiprocessing
5. **Data Serialization**: JSONL and Parquet formats
6. **Configuration Management**: Centralized settings
7. **Logging and Debugging**: Production-ready practices
8. **CLI Design**: User-friendly command-line tools

## 🎯 Project Goals Achievement

✅ **Objective 1 (Ingestion)**: Multi-format unified interface  
✅ **Objective 2 (Sanitization)**: Algorithmic noise removal  
✅ **Objective 3 (Enrichment)**: Semantic serialization for tables  
✅ **Objective 4 (Performance)**: Parallel processing support  

---

**Questions?** 
- Check [README.md](README.md) for usage
- See [HOW_TO_RUN.md](HOW_TO_RUN.md) for setup
- Try [examples.py](examples.py) for advanced features
