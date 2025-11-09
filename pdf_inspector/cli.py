"""CLI argument parsing and validation."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .exceptions import InvalidFolderError, InvalidOutputFileError


class CLIHandler:
    """Handles CLI argument parsing and validation."""
    
    def __init__(self):
        self.parser = self._create_parser()
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """Create and configure argument parser."""
        parser = argparse.ArgumentParser(
            description="CLI tool to inspect all PDFs in a folder and extract metadata.",
            formatter_class=argparse.RawDescriptionHelpFormatter
        )
        
        parser.add_argument(
            "folder_path",
            type=str,
            help="Path to folder containing PDFs"
        )
        
        parser.add_argument(
            "--save",
            type=str,
            metavar="FILENAME",
            help="Save results to file. Must have .json or .csv extension"
        )
        
        return parser
    
    def parse_args(self) -> argparse.Namespace:
        """Parse command line arguments."""
        return self.parser.parse_args()
    
    def validate_folder(self, folder_path: str) -> Path:
        """Validate folder path exists and is a directory.
        
        Args:
            folder_path: Path to folder
            
        Returns:
            Path object if valid
            
        Raises:
            InvalidFolderError: If folder doesn't exist or is not a directory
        """
        path = Path(folder_path).resolve()
        
        if not path.exists():
            raise InvalidFolderError(f"Folder does not exist: {folder_path}")
        
        if not path.is_dir():
            raise InvalidFolderError(f"Path is not a directory: {folder_path}")
        
        return path
    
    def validate_output_file(self, filename: Optional[str]) -> Optional[str]:
        """Validate output file has correct extension.
        
        Args:
            filename: Output filename
            
        Returns:
            Validated filename
            
        Raises:
            InvalidOutputFileError: If extension is not .json or .csv
        """
        if filename is None:
            return None
        
        path = Path(filename)
        extension = path.suffix.lower()
        
        if extension not in ['.json', '.csv']:
            raise InvalidOutputFileError(
                f"Output file must have .json or .csv extension, got: {extension}"
            )
        
        # Check if parent directory exists (don't create it, just validate)
        parent = path.parent.resolve()
        # Only check if parent is not the current directory
        if str(parent) != str(Path.cwd()):
            if not parent.exists():
                raise InvalidOutputFileError(
                    f"Parent directory does not exist: {parent}. "
                    "Please create it first or use a different path."
                )
        
        return filename
    
    def process_args(self) -> tuple[Path, Optional[str]]:
        """Parse and validate all arguments.
        
        Returns:
            Tuple of (folder_path, output_filename)
            
        Raises:
            InvalidFolderError: If folder is invalid
            InvalidOutputFileError: If output file is invalid
        """
        args = self.parse_args()
        
        folder_path = self.validate_folder(args.folder_path)
        output_file = self.validate_output_file(args.save)
        
        return folder_path, output_file

