"""
Chunker Module - Stage C: Segmentation
Handles recursive text splitting with overlap for context preservation
"""
import logging
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter
import config

logger = logging.getLogger(__name__)


class SemanticChunker:
    """
    Chunk text using recursive character splitting with overlap
    Ensures context is maintained across chunk boundaries
    """
    
    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None,
        separators: List[str] = None
    ):
        self.chunk_size = chunk_size or config.CHUNK_CONFIG['chunk_size']
        self.chunk_overlap = chunk_overlap or config.CHUNK_CONFIG['chunk_overlap']
        self.separators = separators or config.CHUNK_CONFIG['separators']
        
        # Initialize LangChain's RecursiveCharacterTextSplitter
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=self.separators,
            length_function=len,
            is_separator_regex=False
        )
        
        logger.info(
            f"Initialized chunker: size={self.chunk_size}, "
            f"overlap={self.chunk_overlap}"
        )
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into chunks with metadata
        
        Returns: List of dicts with:
            - chunk_id: Unique identifier for chunk
            - text: The chunk text
            - metadata: Source metadata + chunk-specific info
        """
        if not text or not text.strip():
            logger.warning("Empty text provided for chunking")
            return []
        
        # Split text into chunks
        chunks = self.splitter.split_text(text)
        
        logger.info(f"Created {len(chunks)} chunks from {len(text)} characters")
        
        # Prepare chunk documents with metadata
        chunk_documents = []
        source_file = metadata.get('source', 'unknown') if metadata else 'unknown'
        
        for idx, chunk_text in enumerate(chunks):
            chunk_metadata = {
                'chunk_id': f"{source_file}_chunk_{idx}",
                'chunk_index': idx,
                'total_chunks': len(chunks),
                'chunk_size': len(chunk_text),
            }
            
            # Merge with original metadata
            if metadata:
                chunk_metadata.update(metadata)
            
            chunk_documents.append({
                'text': chunk_text,
                'metadata': chunk_metadata
            })
        
        return chunk_documents
    
    def chunk_documents(self, processed_docs: List[Dict]) -> List[Dict]:
        """
        Chunk multiple processed documents
        
        Args:
            processed_docs: List of {text: str, metadata: dict}
        
        Returns:
            List of chunk documents
        """
        all_chunks = []
        
        for doc in processed_docs:
            text = doc.get('text', '')
            metadata = doc.get('metadata', {})
            
            chunks = self.chunk_text(text, metadata)
            all_chunks.extend(chunks)
        
        logger.info(f"Total chunks created: {len(all_chunks)}")
        return all_chunks
    
    def get_statistics(self, chunks: List[Dict]) -> Dict:
        """Get statistics about chunks"""
        if not chunks:
            return {}
        
        chunk_sizes = [len(chunk['text']) for chunk in chunks]
        
        return {
            'total_chunks': len(chunks),
            'avg_chunk_size': sum(chunk_sizes) / len(chunk_sizes),
            'min_chunk_size': min(chunk_sizes),
            'max_chunk_size': max(chunk_sizes),
            'total_characters': sum(chunk_sizes)
        }


class AdaptiveChunker(SemanticChunker):
    """
    Advanced chunker that adapts chunk size based on content type
    """
    
    def __init__(self):
        super().__init__()
        self.content_type_configs = {
            'pdf': {'chunk_size': 1000, 'chunk_overlap': 150},
            'excel': {'chunk_size': 800, 'chunk_overlap': 100},
            'docx': {'chunk_size': 1200, 'chunk_overlap': 180},
            'csv': {'chunk_size': 800, 'chunk_overlap': 100},
        }
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """Chunk text with adaptive parameters based on content type"""
        if metadata:
            content_type = metadata.get('type', 'pdf')
            if content_type in self.content_type_configs:
                # Update splitter with content-specific config
                config_params = self.content_type_configs[content_type]
                self.splitter = RecursiveCharacterTextSplitter(
                    chunk_size=config_params['chunk_size'],
                    chunk_overlap=config_params['chunk_overlap'],
                    separators=self.separators,
                    length_function=len,
                    is_separator_regex=False
                )
        
        return super().chunk_text(text, metadata)
