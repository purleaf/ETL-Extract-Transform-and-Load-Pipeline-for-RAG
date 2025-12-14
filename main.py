"""
Main Entry Point for ETL Pipeline
Provides CLI interface for running the pipeline
"""
import argparse
import logging
from pathlib import Path
import sys

from pipeline import create_pipeline
import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOGGING_CONFIG['level']),
    format=config.LOGGING_CONFIG['format'],
    handlers=[
        logging.FileHandler(config.LOGGING_CONFIG['file']),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def setup_argparse() -> argparse.ArgumentParser:
    """Setup command-line argument parser"""
    parser = argparse.ArgumentParser(
        description='ETL Pipeline for RAG - Process documents for AI-ready format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process all files in default input directory
  python main.py
  
  # Process specific directory
  python main.py --input /path/to/docs
  
  # Process without multiprocessing
  python main.py --no-parallel
  
  # Use custom output name
  python main.py --output my_processed_data
  
  # Process only current directory (non-recursive)
  python main.py --no-recursive
        """
    )
    
    parser.add_argument(
        '-i', '--input',
        type=str,
        default=str(config.INPUT_DIR),
        help=f'Input directory containing documents (default: {config.INPUT_DIR})'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='processed_data',
        help='Output filename (without extension) (default: processed_data)'
    )
    
    parser.add_argument(
        '--no-parallel',
        action='store_true',
        help='Disable parallel processing'
    )
    
    parser.add_argument(
        '--workers',
        type=int,
        default=None,
        help='Number of worker processes (default: auto-detect CPU count)'
    )
    
    parser.add_argument(
        '--no-recursive',
        action='store_true',
        help='Do not search subdirectories'
    )
    
    parser.add_argument(
        '--no-adaptive',
        action='store_true',
        help='Disable adaptive chunking'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['jsonl', 'parquet'],
        default=config.OUTPUT_CONFIG['format'],
        help=f'Output format (default: {config.OUTPUT_CONFIG["format"]})'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    return parser


def main():
    """Main execution function"""
    parser = setup_argparse()
    args = parser.parse_args()
    
    # Update logging level if verbose
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Update output format if specified
    if args.format:
        config.OUTPUT_CONFIG['format'] = args.format
    
    logger.info("="*60)
    logger.info("ETL PIPELINE FOR RAG - STARTING")
    logger.info("="*60)
    
    try:
        # Create pipeline
        pipeline = create_pipeline(
            use_adaptive_chunking=not args.no_adaptive,
            use_multiprocessing=not args.no_parallel,
            num_workers=args.workers
        )
        
        # Process directory
        input_dir = Path(args.input)
        if not input_dir.exists():
            logger.error(f"Input directory does not exist: {input_dir}")
            sys.exit(1)
        
        logger.info(f"Input directory: {input_dir}")
        logger.info(f"Output format: {config.OUTPUT_CONFIG['format']}")
        logger.info(f"Recursive: {not args.no_recursive}")
        logger.info(f"Parallel processing: {not args.no_parallel}")
        
        # Run pipeline
        results = pipeline.process_directory(
            input_dir=input_dir,
            output_filename=args.output,
            recursive=not args.no_recursive
        )
        
        # Print results
        results.print_summary()
        
        logger.info("="*60)
        logger.info("ETL PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("="*60)
        
    except KeyboardInterrupt:
        logger.warning("\nPipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
