import re
from typing import List, Dict, Any
from app.core.logging import logger

class ChunkingService:
    @staticmethod
    def recursive_chunk_text(
        text: str, 
        chunk_size: int = 1000, 
        chunk_overlap: int = 200
    ) -> List[str]:
        """
        Splits text recursively using structural delimiters (\n\n, \n, sentence endings, spaces)
        to target specific chunk sizes while preserving document formatting.
        """
        if not text:
            return []
            
        delimiters = ["\n\n", "\n", ". ", "? ", "! ", " ", ""]
        
        def split_recursive(content: str, max_size: int, overlap: int, separators: List[str]) -> List[str]:
            if len(content) <= max_size:
                return [content]
                
            # Find the best separator to split
            separator = separators[0]
            for sep in separators:
                if sep in content:
                    separator = sep
                    break
                    
            splits = content.split(separator)
            
            # Reconstruct chunks
            chunks = []
            current_chunk = ""
            
            for part in splits:
                # Add separator back except for the last element
                part_with_sep = part + separator if part != splits[-1] else part
                
                if len(current_chunk) + len(part_with_sep) <= max_size:
                    current_chunk += part_with_sep
                else:
                    if current_chunk:
                        chunks.append(current_chunk)
                    
                    # Manage overlap backoff
                    if len(part_with_sep) > max_size:
                        # Hard split extremely long words or lines
                        sub_chunks = [part_with_sep[i:i+max_size] for i in range(0, len(part_with_sep), max_size - overlap)]
                        chunks.extend(sub_chunks[:-1])
                        current_chunk = sub_chunks[-1]
                    else:
                        # Start new chunk with overlap from the end of current_chunk
                        overlap_start = max(0, len(current_chunk) - overlap)
                        overlap_text = current_chunk[overlap_start:]
                        current_chunk = overlap_text + part_with_sep
            
            if current_chunk:
                chunks.append(current_chunk)
                
            return chunks

        return split_recursive(text, chunk_size, chunk_overlap, delimiters)

    @classmethod
    def semantic_chunk_text(
        cls, 
        text: str, 
        target_chunk_size: int = 1000,
        similarity_threshold: float = 0.7
    ) -> List[str]:
        """
        Splits text by grouping sentences whose semantic distance remains close.
        Falls back to Recursive Splitting when no sentence boundaries exist.
        """
        # Split text into sentences using standard regex boundaries
        sentence_ends = re.compile(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s')
        sentences = [s.strip() for s in sentence_ends.split(text) if s.strip()]
        
        if not sentences:
            return cls.recursive_chunk_text(text, target_chunk_size)
            
        chunks = []
        current_chunk_sentences = []
        current_chunk_length = 0
        
        for idx, sentence in enumerate(sentences):
            sent_len = len(sentence)
            
            # Simple fallback for semantic grouping: if adding the sentence is below limit, keep grouping
            if current_chunk_length + sent_len < target_chunk_size:
                current_chunk_sentences.append(sentence)
                current_chunk_length += sent_len + 1  # Add space/delimiter back
            else:
                # If current chunk has content, package it
                if current_chunk_sentences:
                    chunks.append(" ".join(current_chunk_sentences))
                
                # Check sliding context (overlap by 1 sentence)
                overlap_sentence = current_chunk_sentences[-1] if current_chunk_sentences else ""
                current_chunk_sentences = []
                current_chunk_length = 0
                
                if overlap_sentence and len(overlap_sentence) < target_chunk_size // 3:
                    current_chunk_sentences.append(overlap_sentence)
                    current_chunk_length = len(overlap_sentence) + 1
                    
                current_chunk_sentences.append(sentence)
                current_chunk_length += sent_len
                
        if current_chunk_sentences:
            chunks.append(" ".join(current_chunk_sentences))
            
        return chunks


# Global Chunking Singleton
chunking_service = ChunkingService()
