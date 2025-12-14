"""
Pipeline Module - Main ETL Orchestration
Coordinates all stages: Extract -> Transform -> Load
"""
import logging
from pathlib import Path
from typing import List, Dict, Optional
from concurrent.futures import ProcessPoolExecutor, as_completed
from tqdm import tqdm
import multiprocessing

from extractors import ExtractorFactory
from processors import DocumentProcessor
from chunker import SemanticChunker, AdaptiveChunker
from loader import PipelineResults
import config

logger = logging.getLogger(__name__)


class ETLPipeline:
    """
    Main ETL Pipeline for RAG data preprocessing
    
    Stages:
    1. Extract: Read files and extract content
    2. Transform: Clean, normalize, and serialize
    3. Chunk: Split into semantic chunks
    4. Load: Save to output format
    """
    
    def __init__(
        self,
        use_adaptive_chunking: bool = True,
        use_multiprocessing: bool = None,
        num_workers: int = None
    ):
        self.extractor_factory = ExtractorFactory()
        self.processor = DocumentProcessor()
        
        # Choose chunking strategy
        if use_adaptive_chunking:
            self.chunker = AdaptiveChunker()
        else:
            self.chunker = SemanticChunker()
        
        # Parallel processing config
        self.use_multiprocessing = (
            use_multiprocessing 
            if use_multiprocessing is not None 
            else config.PARALLEL_CONFIG['use_multiprocessing']
        )
        self.num_workers = num_workers or config.PARALLEL_CONFIG['num_workers']
        if self.num_workers is None:
            self.num_workers = multiprocessing.cpu_count()
        
        logger.info(f"Pipeline initialized with {self.num_workers} workers")
    
    def process_single_file(self, file_path: Path) -> Optional[List[Dict]]:
        """
        Process a single file through the pipeline
        
        Returns: List of chunk documents or None if processing failed
        """
        try:
            logger.info(f"Processing: {file_path.name}")
            
            # Stage A: Extract
            extracted = self.extractor_factory.extract(file_path)
            if not extracted:
                logger.warning(f"Extraction failed for {file_path.name}")
                return None
            
            # Stage B: Process (Clean & Transform)
            processed = self.processor.process(extracted)
            if not processed.get('text'):
                logger.warning(f"No text content after processing {file_path.name}")
                return None
            
            # Stage C: Chunk
            chunks = self.chunker.chunk_text(
                processed['text'],
                processed['metadata']
            )
            
            logger.info(f"Created {len(chunks)} chunks from {file_path.name}")
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}", exc_info=True)
            return None
    
    def process_files(self, file_paths: List[Path]) -> PipelineResults:
        """
        Process multiple files through the pipeline
        
        Args:
            file_paths: List of file paths to process
        
        Returns:
            PipelineResults object with all chunks and statistics
        """
        all_chunks = []
        
        if self.use_multiprocessing and len(file_paths) > 1:
            logger.info(f"Processing {len(file_paths)} files with {self.num_workers} workers")
            all_chunks = self._process_parallel(file_paths)
        else:
            logger.info(f"Processing {len(file_paths)} files sequentially")
            all_chunks = self._process_sequential(file_paths)
        
        # Calculate statistics
        stats = self.chunker.get_statistics(all_chunks)
        stats['files_processed'] = len(file_paths)
        stats['chunks_per_file'] = len(all_chunks) / len(file_paths) if file_paths else 0
        
        return PipelineResults(all_chunks, stats)
    
    def _process_sequential(self, file_paths: List[Path]) -> List[Dict]:
        """Process files sequentially with progress bar"""
        all_chunks = []
        
        for file_path in tqdm(file_paths, desc="Processing files"):
            chunks = self.process_single_file(file_path)
            if chunks:
                all_chunks.extend(chunks)
        
        return all_chunks
    
    def _process_parallel(self, file_paths: List[Path]) -> List[Dict]:
        """Process files in parallel using multiprocessing"""
        all_chunks = []
        
        with ProcessPoolExecutor(max_workers=self.num_workers) as executor:
            # Submit all files for processing
            future_to_file = {
                executor.submit(self.process_single_file, fp): fp 
                for fp in file_paths
            }
            
            # Collect results as they complete
            with tqdm(total=len(file_paths), desc="Processing files") as pbar:
                for future in as_completed(future_to_file):
                    file_path = future_to_file[future]
                    try:
                        chunks = future.result()
                        if chunks:
                            all_chunks.extend(chunks)
                    except Exception as e:
                        logger.error(f"Error in parallel processing of {file_path}: {e}")
                    finally:
                        pbar.update(1)
        
        return all_chunks
    
    def process_directory(
        self,
        input_dir: Path = None,
        output_filename: str = "processed_data",
        recursive: bool = True
    ) -> PipelineResults:
        """
        Process all supported files in a directory
        
        Args:
            input_dir: Directory to process (defaults to config.INPUT_DIR)
            output_filename: Name for output file
            recursive: Whether to search subdirectories
        
        Returns:
            PipelineResults object
        """
        input_dir = input_dir or config.INPUT_DIR
        
        # Collect all supported files
        file_paths = self._collect_files(input_dir, recursive)
        
        if not file_paths:
            logger.warning(f"No supported files found in {input_dir}")
            return PipelineResults([], {})
        
        logger.info(f"Found {len(file_paths)} files to process")
        
        # Process files
        results = self.process_files(file_paths)
        
        # Save results
        if results.chunks:
            output_path = results.save(output_filename)
            logger.info(f"Results saved to {output_path}")
        
        return results
    
    def _collect_files(self, directory: Path, recursive: bool = True) -> List[Path]:
        """Collect all supported files from directory"""
        files = []
        
        # Get all supported extensions
        all_extensions = []
        for ext_list in config.SUPPORTED_FORMATS.values():
            all_extensions.extend(ext_list)
        
        if recursive:
            for ext in all_extensions:
                files.extend(directory.rglob(f"*{ext}"))
        else:
            for ext in all_extensions:
                files.extend(directory.glob(f"*{ext}"))
        
        return sorted(files)


def create_pipeline(**kwargs) -> ETLPipeline:
    """
    Factory function to create a pipeline with custom configuration
    
    Args:
        use_adaptive_chunking: Use adaptive chunking strategy
        use_multiprocessing: Enable parallel processing
        num_workers: Number of worker processes
    
    Returns:
        Configured ETLPipeline instance
    """
    return ETLPipeline(**kwargs)
