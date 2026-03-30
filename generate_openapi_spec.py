"""Generate OpenAPI specification for the RAG PDF Extractor API."""

import json
from pathlib import Path

# Create a minimal FastAPI app to generate the spec
try:
    from fastapi import FastAPI, File, UploadFile, Form
    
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
        pass

    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "healthy", "service": "RAG PDF Extractor"}

    # Generate OpenAPI spec
    openapi_spec = app.openapi()
    
    # Save to file
    output_file = Path(__file__).parent / "openapi.json"
    with open(output_file, "w") as f:
        json.dump(openapi_spec, f, indent=2)
    
    print(f"✓ OpenAPI specification generated successfully!")
    print(f"✓ File saved to: {output_file}")
    print(f"✓ Ready to upload to Microsoft Copilot Studio")

except ImportError as e:
    print(f"✗ Error: {e}")
    print("\nPlease install dependencies first:")
    print("  pip install fastapi")
    exit(1)
