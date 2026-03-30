"""JSON formatting module for RAG applications."""

import json
from typing import Dict, Any, List
from pathlib import Path


class JSONFormatter:
    """Format extracted PDF data into JSON suitable for RAG systems."""

    @staticmethod
    def format_for_rag(data: Dict[str, Any], output_format: str = "detailed") -> Dict[str, Any]:
        """Format extracted data for RAG applications.
        
        Args:
            data: Extracted PDF data dictionary.
            output_format: Format type - "detailed", "simple", or "chunked".
            
        Returns:
            Formatted dictionary ready for JSON serialization.
        """
        if output_format == "simple":
            return JSONFormatter._format_simple(data)
        elif output_format == "chunked":
            return JSONFormatter._format_chunked(data)
        else:
            return JSONFormatter._format_detailed(data)

    @staticmethod
    def _format_detailed(data: Dict[str, Any]) -> Dict[str, Any]:
        """Create detailed JSON format with all extracted information."""
        return {
            "document": {
                "metadata": data.get("metadata", {}),
                "pages": data.get("pages", []),
                "blocks": data.get("blocks", []),
                "images": data.get("images", []),
                "links": data.get("links", []),
            }
        }

    @staticmethod
    def _format_simple(data: Dict[str, Any]) -> Dict[str, Any]:
        """Create simplified JSON format with just text and basic metadata."""
        pages = data.get("pages", [])
        full_text = "\n\n".join([page.get("text", "") for page in pages])
        
        return {
            "document": {
                "title": data.get("metadata", {}).get("title", ""),
                "author": data.get("metadata", {}).get("author", ""),
                "page_count": data.get("metadata", {}).get("page_count", 0),
                "full_text": full_text,
                "pages": [
                    {
                        "page_number": page.get("page_number"),
                        "text": page.get("text", "")
                    }
                    for page in pages
                ]
            }
        }

    @staticmethod
    def _format_chunked(data: Dict[str, Any], chunk_size: int = 1000) -> Dict[str, Any]:
        """Create chunked format for RAG vector databases.
        
        Args:
            data: Extracted PDF data.
            chunk_size: Target character count per chunk.
            
        Returns:
            Dictionary with text chunks and metadata.
        """
        pages = data.get("pages", [])
        chunks = []
        
        for page in pages:
            text = page.get("text", "")
            page_num = page.get("page_number", 0)
            
            # Split text into chunks
            if len(text) <= chunk_size:
                chunks.append({
                    "chunk_id": len(chunks),
                    "page_number": page_num,
                    "text": text,
                    "char_count": len(text)
                })
            else:
                # Split by paragraphs first
                paragraphs = text.split("\n\n")
                current_chunk = ""
                
                for para in paragraphs:
                    if len(current_chunk) + len(para) <= chunk_size:
                        current_chunk += para + "\n\n"
                    else:
                        if current_chunk:
                            chunks.append({
                                "chunk_id": len(chunks),
                                "page_number": page_num,
                                "text": current_chunk.strip(),
                                "char_count": len(current_chunk)
                            })
                        current_chunk = para + "\n\n"
                
                if current_chunk:
                    chunks.append({
                        "chunk_id": len(chunks),
                        "page_number": page_num,
                        "text": current_chunk.strip(),
                        "char_count": len(current_chunk)
                    })
        
        return {
            "document": {
                "metadata": data.get("metadata", {}),
                "chunk_count": len(chunks),
                "chunks": chunks
            }
        }

    @staticmethod
    def save_to_file(data: Dict[str, Any], output_path: str, indent: int = 2):
        """Save formatted data to JSON file.
        
        Args:
            data: Dictionary to save.
            output_path: Path to output JSON file.
            indent: JSON indentation level.
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)

    @staticmethod
    def to_json_string(data: Dict[str, Any], indent: int = 2) -> str:
        """Convert data to JSON string.
        
        Args:
            data: Dictionary to convert.
            indent: JSON indentation level.
            
        Returns:
            JSON string representation.
        """
        return json.dumps(data, indent=indent, ensure_ascii=False)
