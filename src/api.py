"""FastAPI web service for RAG PDF Extractor."""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
import tempfile
import os
from pathlib import Path
from pdf_extractor import PDFExtractor
from json_formatter import JSONFormatter
import uvicorn

app = FastAPI(
    title="RAG PDF Extractor API",
    description="Extract structured data from PDFs for RAG applications",
    version="1.0.0"
)

@app.post("/extract")
async def extract_pdf(
    file: UploadFile = File(...),
    format_type: str = Form("detailed", description="Output format: detailed, simple, or chunked"),
    chunk_size: int = Form(1000, description="Chunk size for chunked format")
):
    """
    Extract data from uploaded PDF file.

    Args:
        file: PDF file to extract
        format_type: Output format type
        chunk_size: Chunk size for chunked format

    Returns:
        JSON response with extracted data
    """
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
        temp_file.write(await file.read())
        temp_path = temp_file.name

    try:
        # Extract data from PDF
        with PDFExtractor(temp_path) as extractor:
            raw_data = extractor.extract_all()

        # Format for RAG
        if format_type == "chunked":
            formatted_data = JSONFormatter.format_for_rag(
                raw_data,
                output_format=format_type
            )
        else:
            formatted_data = JSONFormatter.format_for_rag(
                raw_data,
                output_format=format_type
            )

        return JSONResponse(content=formatted_data)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
    finally:
        # Clean up temporary file
        os.unlink(temp_path)

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "RAG PDF Extractor"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)