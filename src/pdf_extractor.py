"""PDF extraction module using PyMuPDF."""

import fitz  # PyMuPDF
from typing import Dict, List, Any, Optional
from pathlib import Path


class PDFExtractor:
    """Extract structured data from PDF files for RAG applications."""

    def __init__(self, pdf_path: str):
        """Initialize the PDF extractor.
        
        Args:
            pdf_path: Path to the PDF file to extract.
        """
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        self.doc = fitz.open(str(self.pdf_path))

    def extract_metadata(self) -> Dict[str, Any]:
        """Extract PDF metadata.
        
        Returns:
            Dictionary containing PDF metadata.
        """
        metadata = self.doc.metadata or {}
        def safe_str(val):
            return val.strip() if isinstance(val, str) else str(val) if val is not None else ""
        return {
            "title": safe_str(metadata.get("title")),
            "author": safe_str(metadata.get("author")),
            "subject": safe_str(metadata.get("subject")),
            "keywords": safe_str(metadata.get("keywords")),
            "creator": safe_str(metadata.get("creator")),
            "producer": safe_str(metadata.get("producer")),
            "creation_date": safe_str(metadata.get("creationDate")),
            "modification_date": safe_str(metadata.get("modDate")),
            "page_count": self.doc.page_count,
        }

    def extract_text_by_page(self) -> List[Dict[str, Any]]:
        """Extract text content from each page.
        
        Returns:
            List of dictionaries containing page number and text content.
        """
        pages = []
        for page_num in range(self.doc.page_count):
            page = self.doc[page_num]
            text = page.get_text("text")
            # Only call strip if text is a string
            if isinstance(text, str):
                clean_text = text.strip()
            else:
                clean_text = "" if text is None else str(text)
            pages.append({
                "page_number": page_num + 1,
                "text": clean_text,
                "char_count": len(clean_text),
            })
        return pages

    def extract_text_blocks(self) -> List[Dict[str, Any]]:
        """Extract text as structured blocks with position information.
        
        Returns:
            List of text blocks with positioning data.
        """
        blocks = []
        for page_num in range(self.doc.page_count):
            page = self.doc[page_num]
            text_blocks = page.get_text("blocks")
            
            for block in text_blocks:
                # block format: (x0, y0, x1, y1, "text", block_no, block_type)
                if len(block) >= 5:
                    blocks.append({
                        "page_number": page_num + 1,
                        "text": block[4].strip(),
                        "bbox": {
                            "x0": block[0],
                            "y0": block[1],
                            "x1": block[2],
                            "y1": block[3],
                        },
                        "block_number": block[5] if len(block) > 5 else None,
                    })
        
        return blocks

    def extract_images_info(self) -> List[Dict[str, Any]]:
        """Extract information about images in the PDF.
        
        Returns:
            List of dictionaries containing image metadata.
        """
        images = []
        for page_num in range(self.doc.page_count):
            page = self.doc[page_num]
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                xref = img[0]
                images.append({
                    "page_number": page_num + 1,
                    "image_index": img_index,
                    "xref": xref,
                    "width": img[2] if len(img) > 2 else None,
                    "height": img[3] if len(img) > 3 else None,
                })
        
        return images

    def extract_links(self) -> List[Dict[str, Any]]:
        """Extract hyperlinks from the PDF.
        
        Returns:
            List of dictionaries containing link information.
        """
        links = []
        for page_num in range(self.doc.page_count):
            page = self.doc[page_num]
            link_list = page.get_links()
            
            for link in link_list:
                links.append({
                    "page_number": page_num + 1,
                    "uri": link.get("uri", ""),
                    "type": link.get("kind", ""),
                    "bbox": {
                        "x0": link["from"][0] if "from" in link else None,
                        "y0": link["from"][1] if "from" in link else None,
                        "x1": link["from"][2] if "from" in link else None,
                        "y1": link["from"][3] if "from" in link else None,
                    },
                })
        
        return links

    def extract_all(self) -> Dict[str, Any]:
        """Extract all available data from the PDF.
        
        Returns:
            Dictionary containing all extracted data.
        """
        return {
            "metadata": self.extract_metadata(),
            "pages": self.extract_text_by_page(),
            "blocks": self.extract_text_blocks(),
            "images": self.extract_images_info(),
            "links": self.extract_links(),
        }

    def close(self):
        """Close the PDF document."""
        if self.doc:
            self.doc.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
