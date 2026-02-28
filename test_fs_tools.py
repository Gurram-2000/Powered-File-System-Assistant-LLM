"""
Unit tests for File System Tools and LLM Assistant

This module contains comprehensive tests for all file system operations
and LLM integration functionality.
"""

import unittest
import tempfile
import os
import json
from pathlib import Path

from fs_tools import (
    FileSystemTools,
    read_file,
    list_files,
    write_file,
    search_in_file
)


class TestFileSystemTools(unittest.TestCase):
    """Test cases for FileSystemTools class."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.test_dir, "test.txt")
        self.test_content = "Hello World\nPython is awesome\nTesting is important"
        
        with open(self.test_file, 'w') as f:
            f.write(self.test_content)

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.test_dir)

    def test_read_file_success(self):
        """Test successful file reading."""
        result = read_file(self.test_file)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['content'], self.test_content)
        self.assertIsNotNone(result['metadata'])
        self.assertEqual(result['metadata']['name'], 'test.txt')

    def test_read_file_not_found(self):
        """Test reading non-existent file."""
        result = read_file("/nonexistent/path/file.txt")
        
        self.assertFalse(result['success'])
        self.assertIn("not found", result['error'].lower())

    def test_list_files_success(self):
        """Test successful directory listing."""
        # Create multiple test files
        for i in range(3):
            with open(os.path.join(self.test_dir, f"file{i}.txt"), 'w') as f:
                f.write(f"Content {i}")

        result = list_files(self.test_dir)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['count'], 4)  # 3 new + 1 from setUp
        self.assertEqual(len(result['files']), 4)

    def test_list_files_with_filter(self):
        """Test directory listing with extension filter."""
        # Create files with different extensions
        with open(os.path.join(self.test_dir, "doc.pdf"), 'w') as f:
            f.write("PDF content")

        result = list_files(self.test_dir, ".txt")
        
        self.assertTrue(result['success'])
        self.assertEqual(result['filtered_count'], 1)

    def test_write_file_success(self):
        """Test successful file writing."""
        new_file = os.path.join(self.test_dir, "new.txt")
        content = "New content"
        
        result = write_file(new_file, content)
        
        self.assertTrue(result['success'])
        self.assertGreater(result['bytes_written'], 0)
        
        # Verify file was actually written
        with open(new_file, 'r') as f:
            self.assertEqual(f.read(), content)

    def test_write_file_creates_directories(self):
        """Test that write_file creates directories."""
        nested_path = os.path.join(self.test_dir, "subdir", "nested", "file.txt")
        content = "Nested content"
        
        result = write_file(nested_path, content)
        
        self.assertTrue(result['success'])
        self.assertTrue(os.path.exists(nested_path))

    def test_search_in_file_success(self):
        """Test successful keyword search."""
        result = search_in_file(self.test_file, "Python")
        
        self.assertTrue(result['success'])
        self.assertGreater(result['matches_count'], 0)
        self.assertGreater(len(result['matches']), 0)

    def test_search_in_file_case_insensitive(self):
        """Test case-insensitive search."""
        result = search_in_file(self.test_file, "python")
        
        self.assertTrue(result['success'])
        self.assertGreater(result['matches_count'], 0)

    def test_search_in_file_no_match(self):
        """Test search with no matches."""
        result = search_in_file(self.test_file, "NonExistentKeyword")
        
        self.assertTrue(result['success'])
        self.assertEqual(result['matches_count'], 0)

    def test_search_in_file_with_context(self):
        """Test search result includes context."""
        result = search_in_file(self.test_file, "awesome")
        
        self.assertTrue(result['success'])
        self.assertEqual(result['matches_count'], 1)
        match = result['matches'][0]
        self.assertIn('context', match)
        self.assertIn('line_number', match)


class TestFileMetadata(unittest.TestCase):
    """Test cases for file metadata extraction."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.test_dir, "test.txt")
        
        with open(self.test_file, 'w') as f:
            f.write("Test content")

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.test_dir)

    def test_metadata_contains_required_fields(self):
        """Test that metadata contains all required fields."""
        result = read_file(self.test_file)
        metadata = result['metadata']
        
        required_fields = ['name', 'path', 'size_bytes', 'extension', 'modified_date']
        for field in required_fields:
            self.assertIn(field, metadata)

    def test_metadata_size_calculation(self):
        """Test that file size is correctly calculated."""
        result = read_file(self.test_file)
        metadata = result['metadata']
        
        self.assertGreater(metadata['size_bytes'], 0)
        self.assertEqual(metadata['size_kb'], round(metadata['size_bytes'] / 1024, 2))


class TestErrorHandling(unittest.TestCase):
    """Test cases for error handling."""

    def test_read_file_invalid_path_type(self):
        """Test reading with invalid path type."""
        result = read_file(None)
        self.assertFalse(result['success'])

    def test_list_files_nonexistent_directory(self):
        """Test listing non-existent directory."""
        result = list_files("/nonexistent/directory")
        self.assertFalse(result['success'])

    def test_search_in_file_nonexistent_file(self):
        """Test searching in non-existent file."""
        result = search_in_file("/nonexistent/file.txt", "keyword")
        self.assertFalse(result['success'])


class TestIntegration(unittest.TestCase):
    """Integration tests combining multiple operations."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        
        # Create test files
        self.files = ['resume1.txt', 'resume2.txt', 'document.pdf']
        for filename in self.files:
            filepath = os.path.join(self.test_dir, filename)
            with open(filepath, 'w') as f:
                f.write(f"Content of {filename}\nWith Python experience\n")

    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.test_dir)

    def test_workflow_list_search_read(self):
        """Test complete workflow: list, search, read."""
        # List files
        list_result = list_files(self.test_dir, ".txt")
        self.assertEqual(list_result['filtered_count'], 2)
        
        # Search in first file
        first_file = list_result['files'][0]['path']
        search_result = search_in_file(first_file, "Python")
        self.assertGreater(search_result['matches_count'], 0)
        
        # Read first file
        read_result = read_file(first_file)
        self.assertTrue(read_result['success'])

    def test_workflow_create_search(self):
        """Test workflow: create file then search it."""
        new_file = os.path.join(self.test_dir, "summary.txt")
        content = "Summary of Python projects and experiences"
        
        # Write file
        write_result = write_file(new_file, content)
        self.assertTrue(write_result['success'])
        
        # Search in new file
        search_result = search_in_file(new_file, "Python")
        self.assertGreater(search_result['matches_count'], 0)


# Test runners
class TestSuite(unittest.TestSuite):
    """Custom test suite."""
    
    def __init__(self):
        super().__init__()
        self.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFileSystemTools))
        self.addTests(unittest.TestLoader().loadTestsFromTestCase(TestFileMetadata))
        self.addTests(unittest.TestLoader().loadTestsFromTestCase(TestErrorHandling))
        self.addTests(unittest.TestLoader().loadTestsFromTestCase(TestIntegration))


if __name__ == "__main__":
    # Run tests with verbose output
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestFileSystemTools))
    suite.addTests(loader.loadTestsFromTestCase(TestFileMetadata))
    suite.addTests(loader.loadTestsFromTestCase(TestErrorHandling))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)
