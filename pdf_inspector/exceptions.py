"""Custom exceptions for PDF Inspector."""


class PDFInspectorError(Exception):
    """Base exception for PDF Inspector."""
    pass


class InvalidFolderError(PDFInspectorError):
    """Raised when folder path is invalid."""
    pass


class InvalidOutputFileError(PDFInspectorError):
    """Raised when output file extension is invalid."""
    pass


class CorruptedPDFError(PDFInspectorError):
    """Raised when PDF is corrupted."""
    pass


class NotAPDFError(PDFInspectorError):
    """Raised when file is not a valid PDF."""
    pass


class PermissionDeniedError(PDFInspectorError):
    """Raised when permission is denied."""
    pass


class EncryptedPDFError(PDFInspectorError):
    """Raised when PDF is password-protected."""
    pass

