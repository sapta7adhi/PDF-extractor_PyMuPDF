"""Main CLI interface for RAG PDF Extractor."""

import argparse
import sys
from pathlib import Path
from pdf_extractor import PDFExtractor
from json_formatter import JSONFormatter


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Extract structured data from PDFs for RAG applications"
    )
    parser.add_argument(
        "pdf_path",
        type=str,
        help="Path to the PDF file to extract"
    )
    parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["detailed", "simple", "chunked"],
        default="detailed",
        help="Output format type (default: detailed)"
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=1000,
        help="Chunk size for chunked format (default: 1000 characters)"
    )
    parser.add_argument(
        "--print",
        action="store_true",
        help="Print JSON to stdout instead of saving to file"
    )
    
    args = parser.parse_args()
    
    # Validate PDF file exists
    pdf_path = Path(args.pdf_path)
    if not pdf_path.exists():
        print(f"Error: PDF file not found: {args.pdf_path}", file=sys.stderr)
        sys.exit(1)
    
    # Determine output path: always use PDF filename
    output_path = pdf_path.with_suffix('.json')
    
    try:
        # Extract data from PDF
        print(f"Extracting data from: {args.pdf_path}")
        with PDFExtractor(args.pdf_path) as extractor:
            raw_data = extractor.extract_all()
        
        # Format for RAG
        print(f"Formatting data as: {args.format}")
        if args.format == "chunked":
            formatted_data = JSONFormatter.format_for_rag(
                raw_data, 
                output_format=args.format
            )
        else:
            formatted_data = JSONFormatter.format_for_rag(
                raw_data, 
                output_format=args.format
            )
        
        # Output results
        if args.print:
            print("\n" + JSONFormatter.to_json_string(formatted_data))
        else:
            JSONFormatter.save_to_file(formatted_data, str(output_path))
            print(f"Successfully saved to: {output_path}")
        
        # Print summary
        metadata = raw_data.get("metadata", {})
        print(f"\nExtracted {metadata.get('page_count', 0)} pages")
        if args.format == "chunked":
            chunk_count = formatted_data.get("document", {}).get("chunk_count", 0)
            print(f"Created {chunk_count} chunks")
        
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
