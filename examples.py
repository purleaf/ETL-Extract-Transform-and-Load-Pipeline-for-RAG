"""
Advanced Usage Examples
Demonstrates various pipeline configurations and use cases
"""
from pathlib import Path
from pipeline import create_pipeline, ETLPipeline
from loader import LoaderFactory
import config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def example_1_basic_usage():
    """Example 1: Basic pipeline usage"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Pipeline Usage")
    print("="*60)
    
    pipeline = create_pipeline()
    results = pipeline.process_directory(
        input_dir=Path("data/input/samples"),
        output_filename="basic_example"
    )
    
    results.print_summary()


def example_2_custom_configuration():
    """Example 2: Custom chunking configuration"""
    print("\n" + "="*60)
    print("EXAMPLE 2: Custom Chunking Configuration")
    print("="*60)
    
    # Temporarily modify config
    original_chunk_size = config.CHUNK_CONFIG['chunk_size']
    config.CHUNK_CONFIG['chunk_size'] = 500  # Smaller chunks
    
    pipeline = create_pipeline(use_adaptive_chunking=False)
    
    # Process a single file
    file_path = Path("data/input/samples/sample_report.txt")
    if file_path.exists():
        chunks = pipeline.process_single_file(file_path)
        print(f"\nCreated {len(chunks)} chunks with size={config.CHUNK_CONFIG['chunk_size']}")
        print(f"First chunk preview: {chunks[0]['text'][:100]}...")
    
    # Restore original config
    config.CHUNK_CONFIG['chunk_size'] = original_chunk_size


def example_3_sequential_processing():
    """Example 3: Sequential (non-parallel) processing for debugging"""
    print("\n" + "="*60)
    print("EXAMPLE 3: Sequential Processing")
    print("="*60)
    
    pipeline = create_pipeline(use_multiprocessing=False)
    
    results = pipeline.process_directory(
        input_dir=Path("data/input/samples"),
        output_filename="sequential_example"
    )
    
    print(f"\nProcessed {results.get_summary()['unique_sources']} files sequentially")


def example_4_parquet_output():
    """Example 4: Output to Parquet format"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Parquet Output Format")
    print("="*60)
    
    # Change output format
    original_format = config.OUTPUT_CONFIG['format']
    config.OUTPUT_CONFIG['format'] = 'parquet'
    
    pipeline = create_pipeline()
    results = pipeline.process_directory(
        input_dir=Path("data/input/samples"),
        output_filename="parquet_example"
    )
    
    print(f"\nSaved to Parquet: data/output/parquet_example.parquet")
    
    # Read back the parquet file
    try:
        import pandas as pd
        df = pd.read_parquet("data/output/parquet_example.parquet")
        print(f"\nParquet file contains {len(df)} rows")
        print("\nFirst 3 rows:")
        print(df[['chunk_id', 'source', 'type']].head(3))
    except Exception as e:
        print(f"Could not read parquet: {e}")
    
    # Restore original format
    config.OUTPUT_CONFIG['format'] = original_format


def example_5_process_specific_files():
    """Example 5: Process specific file types only"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Process Specific Files")
    print("="*60)
    
    pipeline = create_pipeline()
    
    # Get only CSV files
    input_dir = Path("data/input/samples")
    csv_files = list(input_dir.glob("*.csv"))
    
    if csv_files:
        print(f"\nProcessing {len(csv_files)} CSV files only")
        results = pipeline.process_files(csv_files)
        
        print(f"\nCreated {len(results.chunks)} chunks from CSV files")


def example_6_custom_loader():
    """Example 6: Using custom loader directly"""
    print("\n" + "="*60)
    print("EXAMPLE 6: Custom Loader Usage")
    print("="*60)
    
    # Create some dummy chunks
    chunks = [
        {
            'text': 'Sample chunk 1',
            'metadata': {
                'chunk_id': 'custom_1',
                'source': 'example.txt',
                'type': 'text'
            }
        },
        {
            'text': 'Sample chunk 2',
            'metadata': {
                'chunk_id': 'custom_2',
                'source': 'example.txt',
                'type': 'text'
            }
        }
    ]
    
    # Save as JSONL
    jsonl_loader = LoaderFactory.create_loader('jsonl')
    jsonl_path = jsonl_loader.save(chunks, 'custom_loader_example')
    print(f"\nSaved to: {jsonl_path}")
    
    # Read back
    with open(jsonl_path, 'r') as f:
        lines = f.readlines()
        print(f"File contains {len(lines)} lines")


def example_7_statistics_and_analysis():
    """Example 7: Analyzing pipeline statistics"""
    print("\n" + "="*60)
    print("EXAMPLE 7: Statistics and Analysis")
    print("="*60)
    
    pipeline = create_pipeline()
    results = pipeline.process_directory(
        input_dir=Path("data/input/samples"),
        output_filename="stats_example"
    )
    
    summary = results.get_summary()
    
    print("\n📊 Detailed Statistics:")
    print(f"  Total Chunks: {summary['total_chunks']}")
    print(f"  Total Characters: {summary['total_characters']:,}")
    print(f"  Unique Sources: {summary['unique_sources']}")
    
    if 'stats' in summary:
        stats = summary['stats']
        print(f"\n  Average Chunk Size: {stats.get('avg_chunk_size', 0):.2f} chars")
        print(f"  Min Chunk Size: {stats.get('min_chunk_size', 0)} chars")
        print(f"  Max Chunk Size: {stats.get('max_chunk_size', 0)} chars")
        print(f"  Files Processed: {stats.get('files_processed', 0)}")
        print(f"  Chunks per File: {stats.get('chunks_per_file', 0):.2f}")


def example_8_inspect_chunks():
    """Example 8: Inspect individual chunks"""
    print("\n" + "="*60)
    print("EXAMPLE 8: Inspect Individual Chunks")
    print("="*60)
    
    pipeline = create_pipeline()
    
    # Process a single file
    file_path = Path("data/input/samples/financial_data.csv")
    if file_path.exists():
        chunks = pipeline.process_single_file(file_path)
        
        print(f"\nInspecting {len(chunks)} chunks from {file_path.name}:")
        
        for i, chunk in enumerate(chunks[:3]):  # Show first 3 chunks
            print(f"\n--- Chunk {i} ---")
            print(f"ID: {chunk['metadata']['chunk_id']}")
            print(f"Size: {len(chunk['text'])} characters")
            print(f"Preview: {chunk['text'][:150]}...")


def main():
    """Run all examples"""
    print("\n" + "🎯"*30)
    print("ADVANCED USAGE EXAMPLES - ETL PIPELINE")
    print("🎯"*30)
    
    # Make sure sample data exists
    from create_samples import create_sample_data
    try:
        create_sample_data()
    except:
        pass
    
    examples = [
        ("Basic Usage", example_1_basic_usage),
        ("Custom Configuration", example_2_custom_configuration),
        ("Sequential Processing", example_3_sequential_processing),
        ("Parquet Output", example_4_parquet_output),
        ("Specific Files", example_5_process_specific_files),
        ("Custom Loader", example_6_custom_loader),
        ("Statistics", example_7_statistics_and_analysis),
        ("Inspect Chunks", example_8_inspect_chunks),
    ]
    
    print("\nAvailable Examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\n" + "-"*60)
    choice = input("\nEnter example number to run (1-8), or 'all' to run all: ").strip()
    
    if choice.lower() == 'all':
        for name, func in examples:
            try:
                func()
            except Exception as e:
                logger.error(f"Error in {name}: {e}")
    else:
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(examples):
                examples[idx][1]()
            else:
                print("Invalid choice!")
        except ValueError:
            print("Invalid input!")
    
    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
