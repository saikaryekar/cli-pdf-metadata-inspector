"""Report generation and output formatting."""

import json
from pathlib import Path
from typing import List, Optional

import pandas as pd
from tabulate import tabulate

from .models import PDFMetadata, ProcessingError


class ReportGenerator:
    """Generates reports and formats output."""
    
    def __init__(self, metadata_list: List[PDFMetadata], errors: List[ProcessingError]):
        """Initialize ReportGenerator.
        
        Args:
            metadata_list: List of PDF metadata
            errors: List of processing errors
        """
        self.metadata_list = metadata_list
        self.errors = errors
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Human-readable size string
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"
    
    def compute_summary(self) -> dict:
        """Compute summary statistics.
        
        Returns:
            Dictionary with summary statistics
        """
        if not self.metadata_list:
            return {
                "total_pdfs": 0,
                "average_pages": 0.0,
                "average_size_bytes": 0.0,
                "total_size_bytes": 0,
                "total_size_human": "0 B"
            }
        
        total_pdfs = len(self.metadata_list)
        total_pages = sum(pdf.pages for pdf in self.metadata_list)
        total_size_bytes = sum(pdf.size_bytes for pdf in self.metadata_list)
        
        average_pages = total_pages / total_pdfs if total_pdfs > 0 else 0.0
        average_size_bytes = total_size_bytes / total_pdfs if total_pdfs > 0 else 0.0
        
        return {
            "total_pdfs": total_pdfs,
            "average_pages": round(average_pages, 2),
            "average_size_bytes": round(average_size_bytes, 2),
            "total_size_bytes": total_size_bytes,
            "total_size_human": self._format_size(total_size_bytes)
        }
    
    def print_console_output(self):
        """Print summary and individual PDF details to console."""
        summary = self.compute_summary()
        
        # Print summary table
        print("\n" + "="*80)
        print("PDF INSPECTION SUMMARY")
        print("="*80)
        
        summary_data = [
            ["Total PDFs", summary["total_pdfs"]],
            ["Average Pages", f"{summary['average_pages']:.2f}"],
            ["Average Size", self._format_size(summary["average_size_bytes"])],
            ["Total Size", summary["total_size_human"]],
        ]
        
        print(tabulate(summary_data, headers=["Metric", "Value"], tablefmt="grid"))
        
        # Print individual PDF details if any
        if self.metadata_list:
            print("\n" + "="*80)
            print("INDIVIDUAL PDF DETAILS")
            print("="*80)
            
            # Prepare data for table
            table_data = []
            for pdf in self.metadata_list:
                table_data.append([
                    pdf.file_name,
                    pdf.pages,
                    self._format_size(pdf.size_bytes),
                    pdf.author or "N/A",
                    pdf.title or "N/A",
                ])
            
            headers = ["File Name", "Pages", "Size", "Author", "Title"]
            print(tabulate(table_data, headers=headers, tablefmt="grid", maxcolwidths=[40, 8, 12, 20, 30]))
        
        # Print errors if any
        if self.errors:
            print("\n" + "="*80)
            print("ERRORS ENCOUNTERED")
            print("="*80)
            
            error_data = []
            for error in self.errors:
                error_data.append([
                    Path(error.file).name,
                    error.type,
                    error.error
                ])
            
            print(tabulate(error_data, headers=["File", "Error Type", "Message"], tablefmt="grid", maxcolwidths=[40, 20, 40]))
        
        print("\n")
    
    def save_json(self, filename: str):
        """Save results to JSON file.
        
        Args:
            filename: Output JSON filename
        """
        summary = self.compute_summary()
        
        output = {
            "summary": summary,
            "pdfs": [pdf.to_dict() for pdf in self.metadata_list],
            "errors": [error.to_dict() for error in self.errors]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to: {filename}")
    
    def save_csv(self, filename: str):
        """Save results to CSV file.
        
        Args:
            filename: Output CSV filename
        """
        # Create DataFrame from PDF metadata
        if self.metadata_list:
            pdf_data = [pdf.to_dict() for pdf in self.metadata_list]
            df_pdfs = pd.DataFrame(pdf_data)
        else:
            # Empty DataFrame with correct columns
            df_pdfs = pd.DataFrame(columns=[
                "file_path", "file_name", "size_bytes", "pages",
                "file_system_created", "file_system_modified", "author", "title"
            ])
        
        # Create summary DataFrame
        summary = self.compute_summary()
        summary_data = {
            "metric": ["total_pdfs", "average_pages", "average_size_bytes", "total_size_bytes", "total_size_human"],
            "value": [
                summary["total_pdfs"],
                summary["average_pages"],
                summary["average_size_bytes"],
                summary["total_size_bytes"],
                summary["total_size_human"]
            ]
        }
        df_summary = pd.DataFrame(summary_data)
        
        # Create errors DataFrame if any
        if self.errors:
            error_data = [error.to_dict() for error in self.errors]
            df_errors = pd.DataFrame(error_data)
        else:
            df_errors = pd.DataFrame(columns=["file", "error", "type"])
        
        # Write to CSV with multiple sections
        with open(filename, 'w', encoding='utf-8', newline='') as f:
            # Write summary section
            f.write("# SUMMARY\n")
            df_summary.to_csv(f, index=False)
            f.write("\n")
            
            # Write PDFs section
            f.write("# PDFS\n")
            df_pdfs.to_csv(f, index=False)
            f.write("\n")
            
            # Write errors section if any
            if not df_errors.empty:
                f.write("# ERRORS\n")
                df_errors.to_csv(f, index=False)
        
        print(f"Results saved to: {filename}")

