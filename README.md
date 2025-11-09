# CLI PDF Inspector

A command-line tool to inspect all PDFs in a folder and extract metadata.

## Features

- Extract metadata from PDF files (pages, size, dates, author, title)
- Display summary statistics and individual PDF details
- Export results to JSON or CSV format
- Progress bar for large batches
- Comprehensive error handling with detailed logging
- Skip password-protected and corrupted PDFs with warnings

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Inspect PDFs in a folder and display results to console:
```bash
python main.py /path/to/folder
```

### Save Results to File

Save results to JSON:
```bash
python3 main.py /path/to/folder --save results.json
```

Save results to CSV:
```bash
python3 main.py /path/to/folder --save results.csv
```

## Output Formats

### Console Output (Default)
- Summary table with statistics (total PDFs, average pages, total size)
- Individual PDF details table
- Errors encountered (if any)

### JSON Output
Structured JSON with:
- `summary`: Statistics (total PDFs, averages, total size)
- `pdfs`: Array of PDF metadata objects
- `errors`: Array of error objects (if any)

### CSV Output
CSV file with three sections:
- Summary statistics
- Individual PDF data (one row per PDF)
- Errors (if any)

## Metadata Extracted

For each PDF, the tool extracts:
- File path (absolute)
- File name
- File size (bytes)
- Page count
- File system created date
- File system modified date
- Author (from PDF metadata, if available)
- Title (from PDF metadata, if available)

## Error Handling

The tool handles various error scenarios:
- **Corrupted PDFs**: Logged as warnings, skipped, processing continues
- **Invalid PDFs**: Logged as warnings, skipped, processing continues
- **Password-protected PDFs**: Logged as warnings, skipped, processing continues
- **Permission errors**: Logged as errors, skipped, processing continues
- **Empty folders**: Warning message, graceful exit

All errors are included in the output (console, JSON, or CSV) for review.

## Requirements

- Python 3.7+
- PyMuPDF (fitz)
- pandas
- tabulate
- tqdm

## Project Structure

```
pdf_inspector/
├── __init__.py
├── models.py          # Data models (PDFMetadata, ProcessingError)
├── exceptions.py      # Custom exceptions
├── cli.py             # CLI argument parsing
├── inspector.py       # PDF inspection logic
├── reporter.py        # Report generation
└── main.py            # Main entry point
```

## Exit Codes

- `0`: Success (with or without warnings)
- `1`: Fatal error (invalid folder path, invalid output file extension, etc.)

## Examples

```bash
# Inspect PDFs in current directory
python main.py .

# Inspect PDFs and save to JSON
python main.py /home/user/documents --save report.json

# Inspect PDFs and save to CSV
python main.py /home/user/documents --save report.csv
```

