"""Main entry point for CLI PDF Inspector."""

import logging
import sys
from pathlib import Path

from tqdm import tqdm

from .cli import CLIHandler
from .exceptions import InvalidFolderError, InvalidOutputFileError
from .inspector import PDFInspector
from .reporter import ReportGenerator


def setup_logging():
    """Setup logging configuration."""
    logging.basicConfig(
        level=logging.WARNING,  # Only ERROR and WARNING levels
        format='%(levelname)s: %(message)s',
        handlers=[logging.StreamHandler(sys.stderr)]
    )


def main():
    """Main entry point."""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        # Parse and validate CLI arguments
        cli_handler = CLIHandler()
        folder_path, output_file = cli_handler.process_args()
        
        # Initialize inspector
        inspector = PDFInspector(folder_path)
        
        # Find PDF files
        pdf_files = inspector.find_pdf_files()
        
        if not pdf_files:
            logger.warning(f"No PDF files found in: {folder_path}")
            print(f"No PDF files found in: {folder_path}")
            sys.exit(0)
        
        # Inspect all PDFs with progress bar
        metadata_list = []
        print(f"Processing {len(pdf_files)} PDF file(s)...")
        
        for file_path in tqdm(pdf_files, desc="Inspecting PDFs", unit="file"):
            metadata = inspector.extract_metadata(file_path)
            if metadata is not None:
                metadata_list.append(metadata)
        
        errors = inspector.errors
        
        # Generate report
        reporter = ReportGenerator(metadata_list, errors)
        
        # Output results
        if output_file:
            # Save to file
            output_path = Path(output_file)
            if output_path.suffix.lower() == '.json':
                reporter.save_json(output_file)
            elif output_path.suffix.lower() == '.csv':
                reporter.save_csv(output_file)
        else:
            # Print to console
            reporter.print_console_output()
        
        # Exit with appropriate code
        if errors:
            sys.exit(0)  # Success with warnings
        else:
            sys.exit(0)  # Complete success
            
    except (InvalidFolderError, InvalidOutputFileError) as e:
        logger.error(str(e))
        print(f"ERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        print(f"ERROR: Unexpected error occurred: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

