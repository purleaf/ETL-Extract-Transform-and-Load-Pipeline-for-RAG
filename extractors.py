"""
Extractors Module - Stage A: Ingestion
Handles extraction of text from various file formats
"""
import logging
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd
import fitz  # PyMuPDF
from docx import Document
import config

logger = logging.getLogger(__name__)


class BaseExtractor:
    """Base class for all extractors"""
    
    def __init__(self):
        self.supported_extensions = []
    
    def can_handle(self, file_path: Path) -> bool:
        """Check if this extractor can handle the given file"""
        return file_path.suffix.lower() in self.supported_extensions
    
    def extract(self, file_path: Path) -> Dict:
        """Extract content from file"""
        raise NotImplementedError("Subclasses must implement extract()")


class PDFExtractor(BaseExtractor):
    """Extract text from PDF files using PyMuPDF"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = config.SUPPORTED_FORMATS['pdf']
    
    def extract(self, file_path: Path) -> Dict:
        """
        Extract text from PDF with layout analysis
        Returns: {
            'text': str,
            'metadata': dict,
            'pages': list of page texts
        }
        """
        try:
            doc = fitz.open(file_path)
            pages_text = []
            metadata = {
                'source': str(file_path),
                'type': 'pdf',
                'page_count': len(doc),
                'title': doc.metadata.get('title', ''),
                'author': doc.metadata.get('author', '')
            }
            
            for page_num, page in enumerate(doc):
                # Get page dimensions for margin detection
                page_rect = page.rect
                margin = config.PDF_CONFIG['page_margin_threshold']
                
                # Extract text blocks with position info
                blocks = page.get_text("dict")["blocks"]
                page_text_parts = []
                
                for block in blocks:
                    if block['type'] == 0:  # Text block
                        # Check if block is in main content area (not header/footer)
                        bbox = block['bbox']
                        if (bbox[1] > margin and  # Not in top margin (header)
                            bbox[3] < page_rect.height - margin):  # Not in bottom margin (footer)
                            
                            # Extract text from lines in block
                            for line in block.get('lines', []):
                                for span in line.get('spans', []):
                                    text = span.get('text', '').strip()
                                    if len(text) >= config.PDF_CONFIG['min_text_length']:
                                        page_text_parts.append(text)
                
                page_text = ' '.join(page_text_parts)
                pages_text.append(page_text)
            
            doc.close()
            
            full_text = '\n\n'.join(pages_text)
            
            return {
                'text': full_text,
                'metadata': metadata,
                'pages': pages_text
            }
            
        except Exception as e:
            logger.error(f"Error extracting PDF {file_path}: {e}")
            return {'text': '', 'metadata': {'source': str(file_path), 'error': str(e)}, 'pages': []}


class ExcelExtractor(BaseExtractor):
    """Extract data from Excel files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = config.SUPPORTED_FORMATS['excel']
    
    def extract(self, file_path: Path) -> Dict:
        """
        Extract data from Excel file
        Returns structured data for later serialization
        """
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            sheets_data = {}
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                # Convert to records for easier processing
                sheets_data[sheet_name] = {
                    'dataframe': df,
                    'columns': df.columns.tolist(),
                    'rows': len(df)
                }
            
            metadata = {
                'source': str(file_path),
                'type': 'excel',
                'sheet_count': len(sheets_data),
                'sheets': list(sheets_data.keys())
            }
            
            return {
                'sheets': sheets_data,
                'metadata': metadata,
                'raw_data': True  # Flag to indicate this needs serialization
            }
            
        except Exception as e:
            logger.error(f"Error extracting Excel {file_path}: {e}")
            return {'sheets': {}, 'metadata': {'source': str(file_path), 'error': str(e)}}


class CSVExtractor(BaseExtractor):
    """Extract data from CSV files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = config.SUPPORTED_FORMATS['csv']
    
    def extract(self, file_path: Path) -> Dict:
        """Extract data from CSV file"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                raise ValueError(f"Could not read {file_path} with any supported encoding")
            
            metadata = {
                'source': str(file_path),
                'type': 'csv',
                'rows': len(df),
                'columns': df.columns.tolist()
            }
            
            return {
                'sheets': {'data': {'dataframe': df, 'columns': df.columns.tolist(), 'rows': len(df)}},
                'metadata': metadata,
                'raw_data': True
            }
            
        except Exception as e:
            logger.error(f"Error extracting CSV {file_path}: {e}")
            return {'sheets': {}, 'metadata': {'source': str(file_path), 'error': str(e)}}


class DOCXExtractor(BaseExtractor):
    """Extract text from DOCX files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = config.SUPPORTED_FORMATS['docx']
    
    def extract(self, file_path: Path) -> Dict:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            
            paragraphs = []
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    paragraphs.append(text)
            
            full_text = '\n\n'.join(paragraphs)
            
            metadata = {
                'source': str(file_path),
                'type': 'docx',
                'paragraph_count': len(paragraphs)
            }
            
            return {
                'text': full_text,
                'metadata': metadata,
                'paragraphs': paragraphs
            }
            
        except Exception as e:
            logger.error(f"Error extracting DOCX {file_path}: {e}")
            return {'text': '', 'metadata': {'source': str(file_path), 'error': str(e)}, 'paragraphs': []}


class ExtractorFactory:
    """Factory to get the appropriate extractor for a file"""
    
    def __init__(self):
        self.extractors = [
            PDFExtractor(),
            ExcelExtractor(),
            CSVExtractor(),
            DOCXExtractor()
        ]
    
    def get_extractor(self, file_path: Path) -> Optional[BaseExtractor]:
        """Get appropriate extractor for file type"""
        for extractor in self.extractors:
            if extractor.can_handle(file_path):
                return extractor
        return None
    
    def extract(self, file_path: Path) -> Optional[Dict]:
        """Extract content from file using appropriate extractor"""
        extractor = self.get_extractor(file_path)
        if extractor:
            logger.info(f"Extracting {file_path.name} using {extractor.__class__.__name__}")
            return extractor.extract(file_path)
        else:
            logger.warning(f"No extractor found for {file_path.name}")
            return None
