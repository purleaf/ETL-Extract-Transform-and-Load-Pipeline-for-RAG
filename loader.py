"""
Loader Module - Stage D: Output
Handles serialization to JSONL or Parquet formats
"""
import json
import logging
from pathlib import Path
from typing import List, Dict
import pandas as pd
import config

logger = logging.getLogger(__name__)


class DataLoader:
    """Base class for data loaders"""
    
    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or config.OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save(self, chunks: List[Dict], filename: str) -> Path:
        """Save chunks to file"""
        raise NotImplementedError("Subclasses must implement save()")


class JSONLLoader(DataLoader):
    """
    Save data in JSONL (JSON Lines) format
    Each line is a complete JSON object
    """
    
    def save(self, chunks: List[Dict], filename: str) -> Path:
        """
        Save chunks to JSONL file
        
        Args:
            chunks: List of chunk dictionaries
            filename: Output filename (without extension)
        
        Returns:
            Path to saved file
        """
        output_path = self.output_dir / f"{filename}.jsonl"
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                for chunk in chunks:
                    # Write each chunk as a single line JSON
                    json_line = json.dumps(chunk, ensure_ascii=False)
                    f.write(json_line + '\n')
            
            logger.info(f"Saved {len(chunks)} chunks to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error saving JSONL: {e}")
            raise


class ParquetLoader(DataLoader):
    """
    Save data in Parquet format
    Optimized for columnar storage and Big Data ecosystems
    """
    
    def save(self, chunks: List[Dict], filename: str) -> Path:
        """
        Save chunks to Parquet file
        
        Args:
            chunks: List of chunk dictionaries
            filename: Output filename (without extension)
        
        Returns:
            Path to saved file
        """
        output_path = self.output_dir / f"{filename}.parquet"
        
        try:
            # Convert chunks to DataFrame
            # Flatten metadata into columns
            rows = []
            for chunk in chunks:
                row = {
                    'text': chunk.get('text', ''),
                    'chunk_id': chunk.get('metadata', {}).get('chunk_id', ''),
                    'chunk_index': chunk.get('metadata', {}).get('chunk_index', 0),
                    'source': chunk.get('metadata', {}).get('source', ''),
                    'type': chunk.get('metadata', {}).get('type', ''),
                }
                
                # Add any additional metadata fields
                metadata = chunk.get('metadata', {})
                for key, value in metadata.items():
                    if key not in row:
                        row[key] = value
                
                rows.append(row)
            
            df = pd.DataFrame(rows)
            
            # Save to Parquet
            compression = config.OUTPUT_CONFIG.get('compression', 'snappy')
            df.to_parquet(output_path, compression=compression, index=False)
            
            logger.info(f"Saved {len(chunks)} chunks to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error saving Parquet: {e}")
            raise


class LoaderFactory:
    """Factory to create appropriate loader based on configuration"""
    
    @staticmethod
    def create_loader(format_type: str = None, output_dir: Path = None) -> DataLoader:
        """
        Create loader based on format type
        
        Args:
            format_type: 'jsonl' or 'parquet'
            output_dir: Directory for output files
        
        Returns:
            Appropriate DataLoader instance
        """
        format_type = format_type or config.OUTPUT_CONFIG['format']
        
        loaders = {
            'jsonl': JSONLLoader,
            'parquet': ParquetLoader
        }
        
        loader_class = loaders.get(format_type.lower())
        if not loader_class:
            raise ValueError(f"Unsupported format: {format_type}")
        
        return loader_class(output_dir)


class PipelineResults:
    """
    Container for pipeline results with utility methods
    """
    
    def __init__(self, chunks: List[Dict], stats: Dict = None):
        self.chunks = chunks
        self.stats = stats or {}
    
    def save(self, filename: str, format_type: str = None) -> Path:
        """Save results using configured format"""
        loader = LoaderFactory.create_loader(format_type)
        return loader.save(self.chunks, filename)
    
    def get_summary(self) -> Dict:
        """Get summary statistics"""
        if not self.chunks:
            return {'total_chunks': 0}
        
        return {
            'total_chunks': len(self.chunks),
            'total_characters': sum(len(c.get('text', '')) for c in self.chunks),
            'unique_sources': len(set(c.get('metadata', {}).get('source', '') for c in self.chunks)),
            'stats': self.stats
        }
    
    def print_summary(self):
        """Print summary to console"""
        summary = self.get_summary()
        print("\n" + "="*50)
        print("PIPELINE RESULTS SUMMARY")
        print("="*50)
        for key, value in summary.items():
            if key != 'stats':
                print(f"{key}: {value}")
        
        if summary.get('stats'):
            print("\nDetailed Statistics:")
            for key, value in summary['stats'].items():
                print(f"  {key}: {value}")
        print("="*50 + "\n")
