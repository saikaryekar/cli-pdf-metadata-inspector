# CLI PDF Inspector

## Goal
CLI tool to inspect all PDFs in a folder and extract metadata.

## Inputs
- Folder path (required, positional argument)
- `--recursive, -r` (optional flag): Process subdirectories recursively
- `--save <filename>` (optional): Save results to file. Must have .json or .csv extension

## Outputs
- **Default**: Print summary table to console (using pandas/tabulate)
- **With --save**: Save results to JSON or CSV file (based on extension)

## Libraries
- `fitz` (PyMuPDF) - PDF metadata extraction
- `argparse` - CLI argument parsing
- `logging` - Error and warning logging
- `json` - JSON file output
- `pandas` - Table formatting and CSV output
- `pathlib.Path` - Path handling
- `tqdm` - Progress bar for large batches (optional)

## Language
Python

## Metadata Fields to Extract
- File path (absolute)
- File name
- File size (bytes)
- Page count
- File system modified date
- File system created date
- Author (from PDF metadata, if available)
- Title (from PDF metadata, if available)

## Summary Statistics
- Total count of PDFs
- Average pages per PDF
- Average file size (bytes)
- Combined total size (bytes)

## Steps

1. **Parse CLI arguments**
   - Use `argparse` to parse folder path (required)
   - Parse `--save <filename>` (optional)
   - Validate `--save` filename has .json or .csv extension, error if invalid

2. **Find PDF files**
   - Use `pathlib.Path` to handle folder path
   - Validate folder exists, error if not found
   - Find all .pdf files in folder
   - Handle empty directory: log warning, exit gracefully

3. **Extract metadata from each PDF**
   - Use PyMuPDF (`fitz`) to open and extract metadata
   - For each PDF:
     - Extract page count
     - Extract file size from filesystem
     - Extract file system dates (created, modified)
     - Extract PDF metadata (author, title, subject, creator, producer) if available
   - Use `tqdm` to show progress bar for large batches

4. **Error handling**
   - Continue processing on errors, collect all errors and report at end
   - Handle specific errors:
     - **Corrupted PDF**: Log warning, skip file, continue
     - **Not a PDF**: Log warning, skip file, continue
     - **Permission denied**: Log error, skip file, continue
     - **Empty directory**: Log warning, exit gracefully
   - Log all errors and warnings to console (ERROR and WARNING levels only)

5. **Compute summary statistics**
   - Calculate total PDF count
   - Calculate average pages
   - Calculate average file size
   - Calculate combined total size (bytes and human-readable)

6. **Format and display results**
   - **Default behavior**: Print summary table to console using pandas/tabulate
   - **With --save flag**:
     - If `.json` extension: Save as JSON with structure:
       ```json
       {
         "summary": { ... },
         "pdfs": [ ... ],
         "errors": [ ... ]
       }
       ```
     - If `.csv` extension: Save as CSV with one row per PDF
   - Include errors in saved output (JSON/CSV) if any occurred

7. **Modular OOP structure**
   - Use classes for clean, extensible code:
     - `PDFInspector` class: Main inspector logic
     - `PDFMetadata` dataclass: Structure for PDF metadata
     - `CLIHandler` class: Argument parsing and validation
     - `ReportGenerator` class: Summary computation and output formatting
   - Separate concerns for future extensions

## Error Handling Details
- All errors are logged to console (ERROR/WARNING levels)
- Processing continues on individual file errors
- Errors are collected and included in final output (if --save is used)
- Exit codes:
  - 0: Success (with or without warnings)
  - 1: Fatal error (invalid folder path, invalid --save extension, etc.)

## Output Format

### Console Output (Default)
- Summary table showing: total PDFs, avg pages, avg size, total size
- Individual PDF details in table format

### JSON Output (--save filename.json)
```json
{
  "summary": {
    "total_pdfs": 10,
    "average_pages": 25.5,
    "average_size_bytes": 1234567.8,
    "total_size_bytes": 12345678,
    "total_size_human": "11.8 MB"
  },
  "pdfs": [
    {
      "file_path": "/absolute/path/to/file.pdf",
      "file_name": "file.pdf",
      "size_bytes": 1234567,
      "pages": 25,
      "file_system_created": "2024-01-01T10:00:00",
      "file_system_modified": "2024-01-01T12:00:00",
      "author": "Author Name",
      "title": "Document Title",
      "subject": "Subject",
      "creator": "Creator App",
      "producer": "Producer App"
    }
  ],
  "errors": [
    {
      "file": "/path/to/corrupted.pdf",
      "error": "PDF is corrupted",
      "type": "CorruptedPDFError"
    }
  ]
}
```

### CSV Output (--save filename.csv)
- One row per PDF with all metadata fields as columns
- Include summary row or separate summary section

---

## Clarifying Questions (Yes/No)

1. **Recursive traversal**: Should the tool follow symbolic links when traversing directories recursively? Skipping recrusive for now
2. **Console output detail**: Should the default console output show individual PDF details in a table, or only the summary statistics? --> Both
3. **CSV summary**: Should CSV output include summary statistics as a separate section/rows, or only individual PDF data? --> Both
4. **Progress bar**: Should the progress bar (tqdm) always be shown, or only when processing more than N files (e.g., >10)? --> Always
5. **Output directory**: Should the tool create parent directories if they don't exist when using `--save`? --> No
6. **File validation**: Should the tool validate that files with .pdf extension are actually valid PDFs before attempting to extract metadata? --> Yes
7. **Password-protected PDFs**: Should password-protected PDFs be skipped silently, or logged with a warning message? --> Skip with log warning
8. **Path format**: Should file paths in output always be absolute, or preserve relative paths when possible? --> Absolute

