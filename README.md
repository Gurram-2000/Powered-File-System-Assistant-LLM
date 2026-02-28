# Powered File System Assistant LLM

A sophisticated Python-based file system assistant powered by Large Language Models (LLM) that enables natural language interaction with files and documents. This project combines advanced file system tools with LLM capabilities for intelligent file management and analysis.

## 🎯 Project Overview

This project is divided into two main parts:

### Part A: Core File System Tools (60%)
A robust Python module (`fs_tools.py`) providing comprehensive file system operations:
- **read_file**: Extract content from PDF, TXT, and DOCX files
- **list_files**: List directory contents with filtering by extension
- **write_file**: Write content to files with automatic directory creation
- **search_in_file**: Case-insensitive keyword search with context

### Part B: LLM Integration (40%)
An intelligent assistant (`llm_file_assistant.py`) that:
- Integrates file system tools with LLM APIs (OpenAI/Anthropic)
- Processes natural language queries
- Automatically invokes appropriate tools
- Manages conversation history

## ✨ Features

### File System Tools
- **Multi-format Support**: Read from PDF, DOCX, and TXT files
- **Rich Metadata**: Extract file size, modification date, and creation date
- **Error Handling**: Graceful error handling with detailed error messages
- **Type Safety**: Full type hints for better IDE support
- **Directory Management**: Automatic directory creation when writing files

### LLM Integration
- **Multi-Provider Support**: OpenAI and Anthropic
- **Tool Calling**: Automatic tool selection based on user queries
- **Conversation Management**: Maintains conversation history
- **Interactive Mode**: Real-time query processing
- **Structured Responses**: JSON-formatted results

## 📋 Requirements

- **Python**: 3.8 or higher
- **Dependencies**: See `requirements.txt`

### Optional LLM APIs
- **OpenAI**: Requires `OPENAI_API_KEY` environment variable
- **Anthropic**: Requires `ANTHROPIC_API_KEY` environment variable

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd Powered-File-System-Assistant-LLM

# Install dependencies
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

For OpenAI:
```bash
set OPENAI_API_KEY=your_api_key_here
set LLM_PROVIDER=openai
```

For Anthropic:
```bash
set ANTHROPIC_API_KEY=your_api_key_here
set LLM_PROVIDER=anthropic
```

### 3. Basic Usage

#### Using File System Tools Directly

```python
from fs_tools import read_file, list_files, write_file, search_in_file

# List all PDF files
result = list_files("./sample_resumes", ".pdf")
print(f"Found {result['filtered_count']} PDF files")

# Read a file
content_result = read_file("./sample_resumes/resume_john_doe.txt")
if content_result['success']:
    print(content_result['content'])

# Search in a file
search_result = search_in_file("./sample_resumes/resume_john_doe.txt", "Python")
print(f"Found {search_result['matches_count']} matches for 'Python'")

# Write a summary file
write_result = write_file("./output/summary.txt", "Summary content here")
print(f"Written {write_result['bytes_written']} bytes")
```

#### Using the LLM Assistant

```python
from llm_file_assistant import LLMFileAssistant

# Initialize the assistant
assistant = LLMFileAssistant(provider="openai")

# Query the assistant
result = assistant.query("List all resumes in the sample_resumes folder")

if result['success']:
    print(f"Response: {result['response']}")
    print(f"Tool calls made: {len(result['tool_calls'])}")
else:
    print(f"Error: {result['error']}")
```

### 4. Example Queries

The assistant understands natural language queries like:

```
"List all PDF files in the resumes folder"
"Read the first resume file and tell me about the candidate's experience"
"Find all resumes mentioning Python expertise"
"Create a summary file comparing all candidates"
"Search for resumes with more than 5 years of experience"
"What are the top skills mentioned across all resumes?"
```

## 📁 Project Structure

```
Powered-File-System-Assistant-LLM/
├── fs_tools.py                 # Core file system tools module
├── llm_file_assistant.py       # LLM integration module
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── sample_resumes/             # Sample resume files
│   ├── resume_john_doe.txt
│   ├── resume_jane_smith.txt
│   ├── resume_robert_johnson.txt
│   ├── resume_sarah_williams.txt
│   ├── resume_michael_brown.txt
│   ├── resume_emily_davis.txt
│   ├── resume_christopher_anderson.txt
│   ├── resume_amanda_martinez.txt
│   └── resume_kevin_taylor.txt
└── output/                     # Output directory for generated files
```

## 🔧 API Reference

### FileSystemTools Class

#### read_file(filepath: str) → Dict

Read content from various file types.

**Parameters:**
- `filepath` (str): Path to the file

**Returns:**
```python
{
    "success": bool,
    "content": str,  # File content
    "metadata": {
        "name": str,
        "path": str,
        "size_bytes": int,
        "size_kb": float,
        "extension": str,
        "modified_date": str,
        "created_date": str
    },
    "error": str | None
}
```

#### list_files(directory: str, extension: Optional[str] = None) → Dict

List files in a directory with optional filtering.

**Parameters:**
- `directory` (str): Path to directory
- `extension` (str, optional): Filter by extension (e.g., '.pdf')

**Returns:**
```python
{
    "success": bool,
    "files": [
        {
            "name": str,
            "path": str,
            "size_bytes": int,
            "extension": str,
            "modified_date": str
        }
    ],
    "count": int,  # Total files
    "filtered_count": int,  # Matching files
    "error": str | None
}
```

#### write_file(filepath: str, content: str) → Dict

Write content to file (creates directories as needed).

**Parameters:**
- `filepath` (str): Path to file
- `content` (str): Content to write

**Returns:**
```python
{
    "success": bool,
    "filepath": str,  # Absolute path
    "bytes_written": int,
    "error": str | None
}
```

#### search_in_file(filepath: str, keyword: str, context_lines: int = 2) → Dict

Search for keyword in file content.

**Parameters:**
- `filepath` (str): Path to file
- `keyword` (str): Keyword to search
- `context_lines` (int): Lines of context (default: 2)

**Returns:**
```python
{
    "success": bool,
    "matches_count": int,
    "matches": [
        {
            "line_number": int,
            "match_line": str,
            "context": str,
            "context_start_line": int,
            "context_end_line": int
        }
    ],
    "error": str | None
}
```

### LLMFileAssistant Class

#### __init__(provider: str = "openai", api_key: Optional[str] = None, model: Optional[str] = None)

Initialize the assistant.

**Parameters:**
- `provider` (str): "openai" or "anthropic"
- `api_key` (str, optional): API key (uses env variable if not provided)
- `model` (str, optional): Specific model to use

**Example:**
```python
assistant = LLMFileAssistant(provider="openai")
```

#### query(user_query: str, max_iterations: int = 5) → Dict

Process a natural language query.

**Parameters:**
- `user_query` (str): Natural language query
- `max_iterations` (int): Max tool calling iterations (default: 5)

**Returns:**
```python
{
    "success": bool,
    "response": str,  # Final response from LLM
    "tool_calls": [
        {
            "function": str,
            "arguments": dict,
            "result": dict
        }
    ],
    "iterations": int,
    "error": str | None
}
```

## 🧪 Testing

Run unit tests:

```bash
pytest tests/ -v
```

Test file system tools:

```bash
python -m fs_tools
```

Run interactive demo:

```bash
python -m llm_file_assistant
```

## 📊 Sample Data

The project includes 9 sample resume files with diverse profiles:

1. **John Doe** - Senior Software Engineer (Python, JavaScript, Java)
2. **Jane Smith** - Data Scientist & ML Engineer (Python, ML, AI)
3. **Robert Johnson** - DevOps & Cloud Engineer (AWS, Kubernetes, Python)
4. **Sarah Williams** - Full Stack Developer (React, Node.js, Python)
5. **Michael Brown** - QA Engineer (Python, Test Automation)
6. **Emily Davis** - Product Manager (Python basics, System Architecture)
7. **Christopher Anderson** - Backend Engineer (Java, Python, Go)
8. **Amanda Martinez** - Security Engineer (Python Security Tools)
9. **Kevin Taylor** - Solutions Architect (Python, Java, Microservices)

## 🎬 Demo Scenarios

### Scenario 1: List and Filter Files
```python
# Query: "List all resume files"
# Assistant will:
# 1. Call list_files("./sample_resumes")
# 2. Return file list with metadata
# 3. Present results in natural language
```

### Scenario 2: Content Analysis
```python
# Query: "Who has the most Python experience?"
# Assistant will:
# 1. List all resume files
# 2. Read each resume file
# 3. Search for "Python" mentions
# 4. Analyze and compare results
# 5. Return analysis in natural language
```

### Scenario 3: File Creation
```python
# Query: "Create a summary of all candidates with cloud experience"
# Assistant will:
# 1. List resume files
# 2. Search each for cloud-related keywords
# 3. Compile results
# 4. Write summary to file
# 5. Return success confirmation
```

## 🔐 Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **File Access**: Ensure proper file permissions and access controls
3. **Input Validation**: The tools validate file paths and content
4. **Error Handling**: Sensitive error information is logged but not exposed

## 🐛 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'openai'"
**Solution:** Install dependencies: `pip install -r requirements.txt`

### Issue: "OPENAI_API_KEY not set"
**Solution:** Set environment variable:
```bash
set OPENAI_API_KEY=your_key_here
```

### Issue: "PDF reading not working"
**Solution:** Ensure PyPDF2 is installed:
```bash
pip install PyPDF2
```

### Issue: "DOCX reading not working"
**Solution:** Ensure python-docx is installed:
```bash
pip install python-docx
```

## 📈 Performance Characteristics

- **File Reading**: < 100ms for text files < 1MB
- **Directory Listing**: O(n) where n = number of files
- **Search**: O(m) where m = file size
- **LLM Query**: 1-5 seconds (depends on model and tool calls)

## 🚀 Future Enhancements

- [ ] Support for additional file formats (XLSX, PPT, etc.)
- [ ] Vector-based semantic search using embeddings
- [ ] Batch file processing with progress tracking
- [ ] OCR support for image-based documents
- [ ] Web UI with real-time streaming responses
- [ ] Multi-user support with user profiles
- [ ] Advanced analytics and reporting features
- [ ] Integration with cloud storage (Google Drive, Dropbox)

## 📝 License

This project is provided as-is for educational purposes.

## 🤝 Contributing

Contributions are welcome! Please ensure:
1. Code follows PEP 8 style guidelines
2. Type hints are included
3. Docstrings are comprehensive
4. Tests are added for new features

## 📞 Support

For issues or questions, please refer to:
- Review the troubleshooting section
- Check API documentation for your chosen LLM provider
- Ensure all dependencies are properly installed

## 📚 References

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Anthropic Claude Documentation](https://docs.anthropic.com)
- [Python Documentation](https://docs.python.org)
- [PyPDF2 Documentation](https://github.com/py-pdf/PyPDF2)
- [python-docx Documentation](https://python-docx.readthedocs.io)

---

**Project Status**: Complete ✅
**Last Updated**: February 2026
**Version**: 1.0.0