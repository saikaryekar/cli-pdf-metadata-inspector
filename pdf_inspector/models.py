"""Data models for PDF metadata."""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional


@dataclass
class PDFMetadata:
    """Data structure for PDF metadata."""
    
    file_path: str
    file_name: str
    size_bytes: int
    pages: int
    file_system_created: Optional[str] = None
    file_system_modified: Optional[str] = None
    author: Optional[str] = None
    title: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON/CSV output."""
        return {
            "file_path": self.file_path,
            "file_name": self.file_name,
            "size_bytes": self.size_bytes,
            "pages": self.pages,
            "file_system_created": self.file_system_created,
            "file_system_modified": self.file_system_modified,
            "author": self.author,
            "title": self.title,
        }


@dataclass
class ProcessingError:
    """Data structure for processing errors."""
    
    file: str
    error: str
    type: str
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON output."""
        return {
            "file": self.file,
            "error": self.error,
            "type": self.type,
        }

