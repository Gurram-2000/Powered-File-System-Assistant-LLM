"""
File System Tools Module

This module provides core file system operations for reading, listing, 
writing, and searching through files. It supports multiple file formats 
including PDF, TXT, and DOCX files.

Author: File System Assistant
Date: February 2026
"""

import os
import mimetypes
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Any
import json

# Optional imports for file type support
try:
    import PyPDF2
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    from docx import Document
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False


class FileSystemTools:
    """
    Handles file system operations including reading, listing, writing, 
    and searching files.
    """

    @staticmethod
    def read_file(filepath: str) -> Dict[str, Any]:
        """
        Read content from various file types (PDF, TXT, DOCX).
        
        Args:
            filepath: Path to the file to read
            
        Returns:
            Dictionary containing:
                - success: bool indicating if read was successful
                - content: Extracted text content
                - metadata: File metadata (name, size, type, modified_date)
                - error: Error message if unsuccessful
                
        Example:
            >>> result = FileSystemTools.read_file("resume.pdf")
            >>> print(result['content'][:100])
        """
        try:
            filepath = Path(filepath)
            
            # Check if file exists
            if not filepath.exists():
                return {
                    "success": False,
                    "content": None,
                    "metadata": None,
                    "error": f"File not found: {filepath}"
                }
            
            # Check if it's a file
            if not filepath.is_file():
                return {
                    "success": False,
                    "content": None,
                    "metadata": None,
                    "error": f"Path is not a file: {filepath}"
                }
            
            # Get file metadata
            metadata = FileSystemTools._get_file_metadata(filepath)
            
            # Read based on file extension
            file_extension = filepath.suffix.lower()
            
            if file_extension == ".pdf":
                content = FileSystemTools._read_pdf(filepath)
            elif file_extension == ".docx":
                content = FileSystemTools._read_docx(filepath)
            elif file_extension == ".txt":
                content = FileSystemTools._read_text(filepath)
            else:
                # Try to read as text anyway
                try:
                    content = FileSystemTools._read_text(filepath)
                except Exception as e:
                    return {
                        "success": False,
                        "content": None,
                        "metadata": metadata,
                        "error": f"Unsupported file type: {file_extension}. Error: {str(e)}"
                    }
            
            return {
                "success": True,
                "content": content,
                "metadata": metadata,
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "content": None,
                "metadata": None,
                "error": f"Error reading file: {str(e)}"
            }

    @staticmethod
    def list_files(directory: str, extension: Optional[str] = None) -> Dict[str, Any]:
        """
        List all files in a directory with optional filtering by extension.
        
        Args:
            directory: Path to the directory
            extension: Optional file extension to filter by (e.g., '.pdf', '.txt')
            
        Returns:
            Dictionary containing:
                - success: bool indicating if operation was successful
                - files: List of file dictionaries with metadata
                - count: Total number of files
                - filtered_count: Number of files matching filter
                - error: Error message if unsuccessful
                
        Example:
            >>> result = FileSystemTools.list_files("./resumes", ".pdf")
            >>> print(f"Found {result['count']} PDF files")
        """
        try:
            dir_path = Path(directory)
            
            # Check if directory exists
            if not dir_path.exists():
                return {
                    "success": False,
                    "files": [],
                    "count": 0,
                    "filtered_count": 0,
                    "error": f"Directory not found: {directory}"
                }
            
            # Check if it's a directory
            if not dir_path.is_dir():
                return {
                    "success": False,
                    "files": [],
                    "count": 0,
                    "filtered_count": 0,
                    "error": f"Path is not a directory: {directory}"
                }
            
            # Get all files
            all_files = []
            for item in dir_path.iterdir():
                if item.is_file():
                    all_files.append(item)
            
            # Filter by extension if provided
            if extension:
                if not extension.startswith('.'):
                    extension = '.' + extension
                filtered_files = [f for f in all_files if f.suffix.lower() == extension.lower()]
            else:
                filtered_files = all_files
            
            # Build metadata for each file
            file_list = []
            for file_path in filtered_files:
                metadata = FileSystemTools._get_file_metadata(file_path)
                file_list.append(metadata)
            
            # Sort by modified date (newest first)
            file_list.sort(key=lambda x: x['modified_date'], reverse=True)
            
            return {
                "success": True,
                "files": file_list,
                "count": len(all_files),
                "filtered_count": len(filtered_files),
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "files": [],
                "count": 0,
                "filtered_count": 0,
                "error": f"Error listing files: {str(e)}"
            }

    @staticmethod
    def write_file(filepath: str, content: str) -> Dict[str, Any]:
        """
        Write content to a file, creating directories if needed.
        
        Args:
            filepath: Path to the file to write
            content: Content to write to the file
            
        Returns:
            Dictionary containing:
                - success: bool indicating if write was successful
                - filepath: Path where file was written
                - bytes_written: Number of bytes written
                - error: Error message if unsuccessful
                
        Example:
            >>> result = FileSystemTools.write_file("output.txt", "Hello World")
            >>> print(f"Wrote {result['bytes_written']} bytes")
        """
        try:
            filepath = Path(filepath)
            
            # Create parent directories if they don't exist
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            # Write content to file
            with open(filepath, 'w', encoding='utf-8') as f:
                bytes_written = f.write(content)
            
            return {
                "success": True,
                "filepath": str(filepath.absolute()),
                "bytes_written": bytes_written,
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "filepath": None,
                "bytes_written": 0,
                "error": f"Error writing file: {str(e)}"
            }

    @staticmethod
    def search_in_file(filepath: str, keyword: str, context_lines: int = 2) -> Dict[str, Any]:
        """
        Search for keywords in file content with surrounding context.
        
        Args:
            filepath: Path to the file to search
            keyword: Keyword to search for (case-insensitive)
            context_lines: Number of lines to show before and after match
            
        Returns:
            Dictionary containing:
                - success: bool indicating if search was successful
                - matches_count: Number of matches found
                - matches: List of match dictionaries with context
                - error: Error message if unsuccessful
                
        Example:
            >>> result = FileSystemTools.search_in_file("resume.txt", "Python")
            >>> print(f"Found {result['matches_count']} matches")
        """
        try:
            filepath = Path(filepath)
            
            # Check if file exists
            if not filepath.exists():
                return {
                    "success": False,
                    "matches_count": 0,
                    "matches": [],
                    "error": f"File not found: {filepath}"
                }
            
            # Read the file first
            read_result = FileSystemTools.read_file(str(filepath))
            if not read_result['success']:
                return {
                    "success": False,
                    "matches_count": 0,
                    "matches": [],
                    "error": read_result['error']
                }
            
            content = read_result['content']
            lines = content.split('\n')
            
            # Search for keyword (case-insensitive)
            keyword_lower = keyword.lower()
            matches = []
            
            for idx, line in enumerate(lines):
                if keyword_lower in line.lower():
                    # Calculate context range
                    start = max(0, idx - context_lines)
                    end = min(len(lines), idx + context_lines + 1)
                    
                    context = '\n'.join(lines[start:end])
                    
                    # Highlight the match line
                    match_line = line.replace(
                        next((word for word in line.split() if keyword_lower in word.lower()), keyword),
                        f"[MATCH: {keyword}]"
                    )
                    
                    matches.append({
                        "line_number": idx + 1,
                        "match_line": match_line,
                        "context": context,
                        "context_start_line": start + 1,
                        "context_end_line": end
                    })
            
            return {
                "success": True,
                "matches_count": len(matches),
                "matches": matches,
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "matches_count": 0,
                "matches": [],
                "error": f"Error searching file: {str(e)}"
            }

    # Private helper methods
    
    @staticmethod
    def _get_file_metadata(filepath: Path) -> Dict[str, Any]:
        """Extract metadata from a file."""
        try:
            stat = filepath.stat()
            return {
                "name": filepath.name,
                "path": str(filepath.absolute()),
                "size_bytes": stat.st_size,
                "size_kb": round(stat.st_size / 1024, 2),
                "extension": filepath.suffix,
                "modified_date": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created_date": datetime.fromtimestamp(stat.st_ctime).isoformat()
            }
        except Exception as e:
            return {
                "name": filepath.name,
                "path": str(filepath.absolute()),
                "error": f"Could not get metadata: {str(e)}"
            }

    @staticmethod
    def _read_text(filepath: Path) -> str:
        """Read plain text file."""
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    @staticmethod
    def _read_pdf(filepath: Path) -> str:
        """Read PDF file."""
        if not PDF_SUPPORT:
            raise ImportError("PyPDF2 is required to read PDF files. Install with: pip install PyPDF2")
        
        text = []
        try:
            with open(filepath, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text.append(page.extract_text())
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
        
        return '\n'.join(text)

    @staticmethod
    def _read_docx(filepath: Path) -> str:
        """Read DOCX file."""
        if not DOCX_SUPPORT:
            raise ImportError("python-docx is required to read DOCX files. Install with: pip install python-docx")
        
        text = []
        try:
            doc = Document(filepath)
            for para in doc.paragraphs:
                text.append(para.text)
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")
        
        return '\n'.join(text)


# Export tools for use as functions
read_file = FileSystemTools.read_file
list_files = FileSystemTools.list_files
write_file = FileSystemTools.write_file
search_in_file = FileSystemTools.search_in_file


if __name__ == "__main__":
    # Example usage
    print("File System Tools Module")
    print("=" * 50)
    
    # Example 1: List files
    print("\nExample 1: List all text files in current directory")
    result = list_files(".", ".txt")
    print(json.dumps(result, indent=2, default=str))
    
    # Example 2: Write file
    print("\nExample 2: Write a test file")
    result = write_file("test_output.txt", "This is a test file\nWith multiple lines\nFor testing purposes")
    print(json.dumps(result, indent=2, default=str))
    
    # Example 3: Read file
    print("\nExample 3: Read the test file")
    result = read_file("test_output.txt")
    print(json.dumps({k: v for k, v in result.items() if k != 'content'}, indent=2, default=str))
    print(f"Content: {result['content'][:100]}...")
    
    # Example 4: Search file
    print("\nExample 4: Search for 'test' in the file")
    result = search_in_file("test_output.txt", "test")
    print(json.dumps(result, indent=2, default=str))
