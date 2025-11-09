"""PDF metadata extraction and inspection."""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional

try:
    import fitz  # PyMuPDF
except ImportError as e:
    error_msg = str(e)
    if "libcrypt" in error_msg or "shared object" in error_msg.lower():
        raise ImportError(
            "PyMuPDF requires system libraries that are not installed.\n"
            "Please install the required system libraries:\n"
            "  Debian/Ubuntu: apt-get install libcrypt1 libcrypt-compat\n"
            "  Or try: apt-get install libcrypt1\n"
            f"Original error: {error_msg}"
        ) from e
    raise

from .exceptions import (
    CorruptedPDFError,
    EncryptedPDFError,
    NotAPDFError,
    PermissionDeniedError,
)
from .models import PDFMetadata, ProcessingError

logger = logging.getLogger(__name__)


class PDFInspector:
    """Main class for inspecting PDF files and extracting metadata."""
    
    def __init__(self, folder_path: Path):
        """Initialize PDF Inspector.
        
        Args:
            folder_path: Path to folder containing PDFs
        """
        self.folder_path = folder_path
        self.errors: List[ProcessingError] = []
    
    def find_pdf_files(self) -> List[Path]:
        """Find all PDF files in the folder.
        
        Returns:
            List of PDF file paths
            
        Note:
            Does not traverse subdirectories (recursive feature skipped for now)
        """
        pdf_files = []
        
        try:
            # Find all .pdf files in the folder (non-recursive)
            for file_path in self.folder_path.iterdir():
                if file_path.is_file() and file_path.suffix.lower() == '.pdf':
                    pdf_files.append(file_path.resolve())
        except PermissionError as e:
            logger.error(f"Permission denied accessing folder: {self.folder_path}")
            raise PermissionDeniedError(f"Permission denied: {e}")
        
        return sorted(pdf_files)  # Sort for consistent output
    
    def _validate_pdf(self, file_path: Path) -> bool:
        """Validate that file is a valid PDF.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            True if valid PDF, False otherwise
        """
        try:
            # Try to open and read PDF header
            with open(file_path, 'rb') as f:
                header = f.read(4)
                return header == b'%PDF'
        except Exception:
            return False
    
    def _is_encrypted(self, doc: fitz.Document) -> bool:
        """Check if PDF is password-protected.
        
        Args:
            doc: PyMuPDF document object
            
        Returns:
            True if encrypted, False otherwise
        """
        return doc.is_encrypted
    
    def extract_metadata(self, file_path: Path) -> Optional[PDFMetadata]:
        """Extract metadata from a PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            PDFMetadata object if successful, None if error occurred
        """
        absolute_path = file_path.resolve()
        
        try:
            # Validate PDF before processing
            if not self._validate_pdf(absolute_path):
                error = ProcessingError(
                    file=str(absolute_path),
                    error="File is not a valid PDF",
                    type="NotAPDFError"
                )
                self.errors.append(error)
                logger.warning(f"Not a valid PDF: {absolute_path}")
                return None
            
            # Open PDF with PyMuPDF
            doc = None
            try:
                doc = fitz.open(str(absolute_path))
            except Exception as e:
                error = ProcessingError(
                    file=str(absolute_path),
                    error=f"Failed to open PDF: {str(e)}",
                    type="CorruptedPDFError"
                )
                self.errors.append(error)
                logger.warning(f"Corrupted PDF: {absolute_path} - {str(e)}")
                return None
            
            try:
                # Check if encrypted
                if self._is_encrypted(doc):
                    error = ProcessingError(
                        file=str(absolute_path),
                        error="PDF is password-protected",
                        type="EncryptedPDFError"
                    )
                    self.errors.append(error)
                    logger.warning(f"Password-protected PDF (skipped): {absolute_path}")
                    return None
                
                # Extract metadata
                metadata = doc.metadata
                page_count = len(doc)
                
                # Get file system information
                stat_info = absolute_path.stat()
                file_size = stat_info.st_size
                
                # Format file system dates
                created_time = datetime.fromtimestamp(stat_info.st_ctime)
                modified_time = datetime.fromtimestamp(stat_info.st_mtime)
                
                # Create PDFMetadata object
                pdf_metadata = PDFMetadata(
                    file_path=str(absolute_path),
                    file_name=absolute_path.name,
                    size_bytes=file_size,
                    pages=page_count,
                    file_system_created=created_time.isoformat(),
                    file_system_modified=modified_time.isoformat(),
                    author=metadata.get('author') or None,
                    title=metadata.get('title') or None,
                )
                
                return pdf_metadata
                
            except Exception as e:
                error = ProcessingError(
                    file=str(absolute_path),
                    error=f"Error extracting metadata: {str(e)}",
                    type="CorruptedPDFError"
                )
                self.errors.append(error)
                logger.warning(f"Error processing PDF: {absolute_path} - {str(e)}")
                return None
            finally:
                # Always close the document
                if doc is not None:
                    doc.close()
                
        except PermissionError as e:
            error = ProcessingError(
                file=str(absolute_path),
                error=f"Permission denied: {str(e)}",
                type="PermissionDeniedError"
            )
            self.errors.append(error)
            logger.error(f"Permission denied: {absolute_path}")
            return None
        except Exception as e:
            error = ProcessingError(
                file=str(absolute_path),
                error=f"Unexpected error: {str(e)}",
                type="UnexpectedError"
            )
            self.errors.append(error)
            logger.error(f"Unexpected error processing {absolute_path}: {str(e)}")
            return None
    
    def inspect_all(self) -> tuple[List[PDFMetadata], List[ProcessingError]]:
        """Inspect all PDFs in the folder.
        
        Returns:
            Tuple of (list of PDFMetadata, list of ProcessingError)
        """
        pdf_files = self.find_pdf_files()
        
        if not pdf_files:
            logger.warning(f"No PDF files found in: {self.folder_path}")
            return [], []
        
        metadata_list = []
        
        # Process each PDF (progress bar will be handled by caller with tqdm)
        for file_path in pdf_files:
            metadata = self.extract_metadata(file_path)
            if metadata is not None:
                metadata_list.append(metadata)
        
        return metadata_list, self.errors

