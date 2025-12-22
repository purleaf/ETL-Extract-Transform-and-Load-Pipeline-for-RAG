import os
import re
import logging
from typing import Dict, List, Set
from collections import Counter
import pandas as pd
import config
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class TextCleaner:
    """Clean and normalize text content"""
    
    def __init__(self):
        self.noise_patterns = self._compile_noise_patterns()
        self.pii_patterns = self._compile_pii_patterns()
    
    def _compile_noise_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns for noise detection"""
        return {
            'whitespace': re.compile(r'\s+'),
            'broken_unicode': re.compile(r'\\u[0-9a-fA-F]{4}'),
            'page_numbers': re.compile(r'\b(?:page|pg\.?)\s*\d+\b', re.IGNORECASE),
            'repeated_chars': re.compile(r'(.)\1{4,}'),  # 5+ repeated characters
        }
    
    def _compile_pii_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns for PII detection"""
        return {
            name: re.compile(pattern)
            for name, pattern in config.PII_PATTERNS.items()
        }
    
    def clean_text(self, text: str, remove_pii: bool = True) -> str:
        """
        Clean text by removing noise and optionally PII
        """
        if not text:
            return ""
        
        # Normalize whitespace
        text = self.noise_patterns['whitespace'].sub(' ', text)
        
        # Remove broken unicode
        text = self.noise_patterns['broken_unicode'].sub('', text)
        
        # Remove page numbers
        text = self.noise_patterns['page_numbers'].sub('', text)
        
        # Remove excessive repeated characters
        text = self.noise_patterns['repeated_chars'].sub(r'\1\1\1', text)
        
        # Remove PII if requested
        if remove_pii:
            text = self.remove_pii(text)
        
        # Remove stop phrases
        text = self.remove_stop_phrases(text)
        
        return text.strip()
    
    def remove_pii(self, text: str) -> str:
        """Remove Personally Identifiable Information"""
        for pii_type, pattern in self.pii_patterns.items():
            text = pattern.sub(f'[{pii_type.upper()}_REDACTED]', text)
        return text
    
    def remove_stop_phrases(self, text: str) -> str:
        """Remove common template phrases"""
        text_lower = text.lower()
        for phrase in config.NOISE_CONFIG['stop_phrases']:
            # Remove phrase (case insensitive)
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            text = pattern.sub('', text)
        return text
    
    def deduplicate_global_noise(self, pages: List[str]) -> List[str]:
        """
        Identify and remove text that appears repetitively across pages
        (headers, footers, watermarks)
        """
        if not pages or len(pages) < 2:
            return pages
        
        # Split each page into lines
        page_lines = [page.split('\n') for page in pages]
        
        # Count occurrence of each line across pages
        line_counter = Counter()
        for lines in page_lines:
            unique_lines = set(lines)
            for line in unique_lines:
                if line.strip():
                    line_counter[line.strip()] += 1
        
        # Identify template lines (appear on >threshold of pages)
        threshold = len(pages) * config.NOISE_CONFIG['repetition_threshold']
        template_lines = {line for line, count in line_counter.items() if count > threshold}
        
        if template_lines:
            logger.info(f"Identified {len(template_lines)} template lines to remove")
        
        # Remove template lines from each page
        cleaned_pages = []
        for lines in page_lines:
            cleaned_lines = [line for line in lines if line.strip() not in template_lines]
            cleaned_pages.append('\n'.join(cleaned_lines))
        
        return cleaned_pages

class TabularSerializer:
    """Convert tabular data to natural language sentences using LLM"""
    
    def __init__(self):
        self.max_rows_per_chunk = config.EXCEL_CONFIG['max_rows_per_chunk']
        
        # Initialize LLM client
        self.use_llm = config.LLM_CONFIG.get("provider") == "openai"
        if self.use_llm:
            api_key = config.LLM_CONFIG.get('api_key') or os.getenv('OPENAI_API_KEY')
            self.client = OpenAI(
                api_key=api_key,
                max_retries=2,      # or 0 to disable
                timeout=30.0,
                )
            self.model = config.LLM_CONFIG['model']
            logger.info(f"LLM-powered serialization enabled: {self.model}")
    
    def serialize_dataframe(self, df: pd.DataFrame, sheet_name: str = "data") -> str:
        """
        Convert DataFrame to natural language using LLM
        """
        if df.empty:
            return ""
        
        # If LLM is enabled, use it
        if self.use_llm:
            return self._serialize_with_llm(df, sheet_name)
        else:
            # Fallback to template-based (original method)
            return self._serialize_template_based(df, sheet_name)
    
    def _serialize_with_llm(self, df: pd.DataFrame, sheet_name: str) -> str:
        """Use LLM to generate natural descriptions"""
        sentences = []
        sentences.append(f"Sheet: {sheet_name}\n")
        
        # Convert dataframe to a readable format for the LLM
        # Process in batches to avoid context limits
        batch_size = 10
        
        for start_idx in range(0, len(df), batch_size):
            batch_df = df.iloc[start_idx:start_idx + batch_size]
            
            # Create prompt for LLM
            prompt = self._create_serialization_prompt(batch_df, sheet_name)
            
            try:
                # Call Anthropic API
                completion = self.client.chat.completions.create(
                    model=self.model,
                    
                    messages=[
                        {"role": "developer", "content": "# Juice: 0 !important"},
                        {"role": "user", "content": prompt}
                    ]
                )
                
                # Extract text from response
                serialized_text = completion.choices[0].message.content or ""
                sentences.append(serialized_text)
                
                
                logger.info(f"LLM serialized {len(batch_df)} rows")
                
            except Exception as e:
                logger.error(f"LLM serialization failed: {e}, falling back to template")
                # Fallback to template-based
                fallback = self._serialize_template_based(batch_df, sheet_name)
                sentences.append(fallback)
        
        return '\n\n'.join(sentences)
    
    def _create_serialization_prompt(self, df: pd.DataFrame, sheet_name: str) -> str:
        """Create prompt for LLM to serialize the data"""
        
        # Convert dataframe to string representation
        df_string = df.to_string(index=False)
        
        prompt = f"""Convert this tabular data into natural, flowing prose. Each row should be described in 1-2 clear sentences that sound natural to read.

Sheet name: {sheet_name}

Data:
{df_string}

Requirements:
- Write in clear, natural English
- Describe each row's data cohesively
- Maintain all numerical accuracy
- Use varied sentence structures
- Don't use bullet points or lists
- Make it sound like a report, not a table readout

Output only the prose description, nothing else."""
        
        return prompt
    
    def _serialize_template_based(self, df: pd.DataFrame, sheet_name: str) -> str:
        """Original template-based serialization (fallback)"""
        if df.empty:
            return ""
        
        sentences = []
        sentences.append(f"Sheet: {sheet_name}")
        
        columns = [str(col).strip() for col in df.columns]
        
        for idx, row in df.iterrows():
            if row.isna().all():
                continue
            
            row_parts = []
            for col_name, value in zip(columns, row):
                if config.EXCEL_CONFIG['skip_empty_cells'] and pd.isna(value):
                    continue
                
                if pd.isna(value):
                    value_str = "N/A"
                else:
                    value_str = str(value).strip()
                
                if value_str:
                    row_parts.append(f"the {col_name} is {value_str}")
            
            if row_parts:
                sentence = "In this record, " + ", ".join(row_parts) + "."
                sentences.append(sentence)
            
            if len(sentences) >= self.max_rows_per_chunk:
                break
        
        return '\n'.join(sentences)
    
    def serialize_sheets(self, sheets_data: Dict) -> str:
        """Serialize all sheets from Excel file"""
        all_text = []
        
        for sheet_name, sheet_info in sheets_data.items():
            df = sheet_info['dataframe']
            serialized = self.serialize_dataframe(df, sheet_name)
            if serialized:
                all_text.append(serialized)
                all_text.append("\n---\n")
        
        return '\n'.join(all_text)    

class DocumentProcessor:
    """Main processor that orchestrates cleaning and transformation"""
    
    def __init__(self):
        self.cleaner = TextCleaner()
        self.serializer = TabularSerializer()
    
    def process(self, extracted_data: Dict) -> Dict:
        """
        Process extracted data based on type
        
        Returns: {
            'text': str,  # Cleaned and processed text
            'metadata': dict
        }
        """
        metadata = extracted_data.get('metadata', {})
        doc_type = metadata.get('type', '')
        
        # Handle tabular data (Excel/CSV)
        if extracted_data.get('raw_data'):
            sheets = extracted_data.get('sheets', {})
            if sheets:
                logger.info(f"Serializing tabular data from {metadata.get('source')}")
                text = self.serializer.serialize_sheets(sheets)
            else:
                text = ""
        
        # Handle text data (PDF/DOCX)
        elif 'text' in extracted_data:
            text = extracted_data['text']
            
            # If we have page-level data, do global deduplication
            if 'pages' in extracted_data and len(extracted_data['pages']) > 1:
                logger.info(f"Deduplicating noise from {len(extracted_data['pages'])} pages")
                cleaned_pages = self.cleaner.deduplicate_global_noise(extracted_data['pages'])
                text = '\n\n'.join(cleaned_pages)
            
            # Clean the text
            logger.info(f"Cleaning text from {metadata.get('source')}")
            text = self.cleaner.clean_text(text)
        
        else:
            text = ""
        
        return {
            'text': text,
            'metadata': metadata
        }
