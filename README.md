# RAG PDF Extractor

A Python tool to extract structured data from PDF files and convert it to JSON format, optimized for Retrieval-Augmented Generation (RAG) applications.

## Features

- **Extract PDF Content**: Text, metadata, images, links, and structural information
- **Multiple Output Formats**: 
  - `detailed` - Complete extraction with all available data
  - `simple` - Basic text and metadata only
  - `chunked` - Text split into chunks for vector databases
- **PyMuPDF Integration**: Fast and reliable PDF processing
- **CLI Interface**: Easy command-line usage
- **REST API**: Web service for integration with other applications
- **Context Manager Support**: Clean resource management

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd rag-pdf-extractor-PyMuPDF
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Extract a PDF to JSON with default settings:
```bash
python src/main.py document.pdf
```

This creates `output.json` with detailed extraction data.

### Command-Line Options

```bash
python src/main.py <pdf_path> [options]

Arguments:
  pdf_path              Path to the PDF file to extract

Options:
  -o, --output PATH     Output JSON file path (default: output.json)
  -f, --format FORMAT   Output format: detailed, simple, or chunked (default: detailed)
  --chunk-size SIZE     Chunk size for chunked format (default: 1000 characters)
  --print               Print JSON to stdout instead of saving to file
```

### Examples

**Simple format** (text and basic metadata only):
```bash
python src/main.py document.pdf -f simple -o simple_output.json
```

**Chunked format** (for RAG/vector databases):
```bash
python src/main.py document.pdf -f chunked --chunk-size 500 -o chunks.json
```

**Print to stdout**:
```bash
python src/main.py document.pdf --print
```

### Programmatic Usage

```python
from src.pdf_extractor import PDFExtractor
from src.json_formatter import JSONFormatter

# Extract data from PDF
with PDFExtractor("document.pdf") as extractor:
    data = extractor.extract_all()

# Format for RAG
formatted = JSONFormatter.format_for_rag(data, output_format="chunked")

# Save to file
JSONFormatter.save_to_file(formatted, "output.json")
```

### API Usage

Start the web service:
```bash
python src/api.py
```

Or using Docker:
```bash
docker-compose up --build
```

#### API Endpoints

**POST /extract**
Extract data from an uploaded PDF file.

Parameters:
- `file` (required): PDF file upload
- `format_type` (optional): "detailed", "simple", or "chunked" (default: "detailed")
- `chunk_size` (optional): Chunk size for chunked format (default: 1000)

Example using curl:
```bash
curl -X POST "http://localhost:8000/extract" \
     -F "file=@document.pdf" \
     -F "format_type=detailed"
```

**GET /health**
Health check endpoint.

## Output Formats

### Detailed Format
Contains all extracted information:
- Full metadata (title, author, dates, etc.)
- Text by page with character counts
- Text blocks with position information (bounding boxes)
- Image metadata (dimensions, references)
- Hyperlinks with positions

### Simple Format
Minimal structure for basic text extraction:
- Basic metadata (title, author, page count)
- Full document text
- Text by page

### Chunked Format
Optimized for RAG and vector databases:
- Metadata
- Text split into configurable chunks
- Page numbers for each chunk
- Character counts per chunk

## Deployment

### Local Development
```bash
# Using Docker Compose
docker-compose up --build

# Direct Python execution
pip install -r requirements.txt
python src/api.py
```

### Production Deployment
See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions on deploying to:
- Azure Container Instances
- Microsoft Copilot Studio integration
- Other cloud platforms

## Project Structure

```
rag-pdf-extractor-PyMuPDF/
├── src/
│   ├── __init__.py           # Package initialization
│   ├── pdf_extractor.py      # Core PDF extraction logic
│   ├── json_formatter.py     # JSON formatting for RAG
│   └── main.py               # CLI interface
├── tests/                    # Test files (to be added)
├── docs/                     # Additional documentation
├── requirements.txt          # Python dependencies
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## Requirements

- Python 3.7+
- PyMuPDF (fitz) 1.26.7

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Acknowledgments

Built with [PyMuPDF](https://pymupdf.readthedocs.io/) for robust PDF processing.
