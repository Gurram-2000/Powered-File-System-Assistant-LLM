"""
LLM File Assistant Module

This module integrates the file system tools with a Large Language Model
to enable natural language queries and automatic tool calling.

Supports OpenAI, Anthropic, and other LLM providers.

Author: File System Assistant
Date: February 2026
"""

import os
import json
import sys
from typing import Optional, Dict, List, Any
from dataclasses import dataclass

from fs_tools import (
    read_file,
    list_files,
    write_file,
    search_in_file
)

# Try to import LLM libraries
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


@dataclass
class ToolCall:
    """Represents a tool call with its function and arguments."""
    function_name: str
    arguments: Dict[str, Any]
    result: Optional[Dict[str, Any]] = None


class LLMFileAssistant:
    """
    Main class for the LLM-powered file system assistant.
    
    Integrates file system tools with LLM capabilities for natural language
    queries about files and their contents.
    """

    # Define available tools for the LLM
    AVAILABLE_TOOLS = [
        {
            "name": "read_file",
            "description": "Read content from various file types (PDF, TXT, DOCX). Extracts text and returns metadata.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to the file to read"
                    }
                },
                "required": ["filepath"]
            }
        },
        {
            "name": "list_files",
            "description": "List all files in a directory with optional filtering by extension. Returns file metadata.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Path to the directory to list"
                    },
                    "extension": {
                        "type": "string",
                        "description": "Optional file extension to filter by (e.g., '.pdf', '.txt', '.docx')"
                    }
                },
                "required": ["directory"]
            }
        },
        {
            "name": "write_file",
            "description": "Write content to a file. Creates directories if needed.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to the file to write"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write to the file"
                    }
                },
                "required": ["filepath", "content"]
            }
        },
        {
            "name": "search_in_file",
            "description": "Search for keywords in file content with surrounding context (case-insensitive).",
            "input_schema": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to the file to search"
                    },
                    "keyword": {
                        "type": "string",
                        "description": "Keyword to search for"
                    },
                    "context_lines": {
                        "type": "integer",
                        "description": "Number of lines to show before and after match (default: 2)"
                    }
                },
                "required": ["filepath", "keyword"]
            }
        }
    ]

    def __init__(self, provider: str = "openai", api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize the LLM File Assistant.
        
        Args:
            provider: LLM provider ("openai" or "anthropic")
            api_key: API key for the provider
            model: Model name to use
            
        Example:
            >>> assistant = LLMFileAssistant(provider="openai")
            >>> result = assistant.query("List all PDF files in ./resumes")
        """
        self.provider = provider.lower()
        self.model = model
        self.api_key = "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"
        self.client = None
        self.conversation_history = []
        
        # Initialize the appropriate client
        if self.provider == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("OpenAI library not available. Install with: pip install openai")
            self.api_key = api_key or os.getenv("OPENAI_API_KEY")
            if not self.api_key:
                raise ValueError("OPENAI_API_KEY not set. Provide via argument or environment variable.")
            self.client = OpenAI(api_key=self.api_key)
            self.model = model or "gpt-4-turbo-preview"
            
        elif self.provider == "anthropic":
            if not ANTHROPIC_AVAILABLE:
                raise ImportError("Anthropic library not available. Install with: pip install anthropic")
            self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
            if not self.api_key:
                raise ValueError("ANTHROPIC_API_KEY not set. Provide via argument or environment variable.")
            self.client = anthropic.Anthropic(api_key=self.api_key)
            self.model = model or "claude-opus-4-1-20250805"
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def query(self, user_query: str, max_iterations: int = 5) -> Dict[str, Any]:
        """
        Process a natural language query and execute appropriate tool calls.
        
        Args:
            user_query: Natural language query
            max_iterations: Maximum number of tool call iterations
            
        Returns:
            Dictionary containing:
                - success: Whether the query was processed successfully
                - response: The final response from the LLM
                - tool_calls: List of tool calls made
                - error: Error message if unsuccessful
                
        Example:
            >>> result = assistant.query("Find resumes mentioning Python")
            >>> print(result['response'])
        """
        try:
            # Add user query to conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_query
            })
            
            tool_calls_made = []
            
            # Iteratively call LLM and process tool calls
            for iteration in range(max_iterations):
                # Get response from LLM
                if self.provider == "openai":
                    response = self._call_openai_with_tools()
                else:  # anthropic
                    response = self._call_anthropic_with_tools()
                
                # Check if we got a final response or need to process tool calls
                if response.get("finish_reason") == "end_turn" or response.get("finish_reason") == "stop":
                    # Final response from LLM
                    return {
                        "success": True,
                        "response": response.get("content", ""),
                        "tool_calls": tool_calls_made,
                        "iterations": iteration + 1,
                        "error": None
                    }
                
                # Process tool calls
                if "tool_calls" in response:
                    for tool_call in response["tool_calls"]:
                        # Execute the tool
                        result = self._execute_tool(
                            tool_call["function_name"],
                            tool_call["arguments"]
                        )
                        
                        tool_calls_made.append({
                            "function": tool_call["function_name"],
                            "arguments": tool_call["arguments"],
                            "result": result
                        })
                        
                        # Add tool result to conversation
                        self.conversation_history.append({
                            "role": "assistant",
                            "content": f"Called tool: {tool_call['function_name']} with args: {json.dumps(tool_call['arguments'])}"
                        })
                        self.conversation_history.append({
                            "role": "user",
                            "content": f"Tool result: {json.dumps(result)}"
                        })
                else:
                    # No tool calls but also no end_turn, might be an error
                    break
            
            return {
                "success": False,
                "response": None,
                "tool_calls": tool_calls_made,
                "error": f"Max iterations ({max_iterations}) reached without final response"
            }
            
        except Exception as e:
            return {
                "success": False,
                "response": None,
                "tool_calls": [],
                "error": f"Error processing query: {str(e)}"
            }

    def _call_openai_with_tools(self) -> Dict[str, Any]:
        """Call OpenAI API with tool support."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.conversation_history,
            tools=[{
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool["description"],
                    "parameters": tool["input_schema"]
                }
            } for tool in self.AVAILABLE_TOOLS],
            tool_choice="auto"
        )
        
        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response.choices[0].message.content or ""
        })
        
        # Extract tool calls if present
        tool_calls = []
        if response.choices[0].message.tool_calls:
            for tool_call in response.choices[0].message.tool_calls:
                tool_calls.append({
                    "function_name": tool_call.function.name,
                    "arguments": json.loads(tool_call.function.arguments)
                })
        
        return {
            "content": response.choices[0].message.content or "",
            "tool_calls": tool_calls,
            "finish_reason": response.choices[0].finish_reason
        }

    def _call_anthropic_with_tools(self) -> Dict[str, Any]:
        """Call Anthropic API with tool support."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            tools=[{
                "name": tool["name"],
                "description": tool["description"],
                "input_schema": tool["input_schema"]
            } for tool in self.AVAILABLE_TOOLS],
            messages=self.conversation_history
        )
        
        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response.content
        })
        
        # Extract tool calls if present
        tool_calls = []
        for content_block in response.content:
            if content_block.type == "tool_use":
                tool_calls.append({
                    "function_name": content_block.name,
                    "arguments": content_block.input
                })
        
        # Get text content
        text_content = ""
        for content_block in response.content:
            if hasattr(content_block, "text"):
                text_content += content_block.text
        
        return {
            "content": text_content,
            "tool_calls": tool_calls,
            "finish_reason": response.stop_reason
        }

    def _execute_tool(self, function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a file system tool."""
        try:
            if function_name == "read_file":
                return read_file(arguments["filepath"])
            elif function_name == "list_files":
                return list_files(
                    arguments["directory"],
                    arguments.get("extension")
                )
            elif function_name == "write_file":
                return write_file(
                    arguments["filepath"],
                    arguments["content"]
                )
            elif function_name == "search_in_file":
                return search_in_file(
                    arguments["filepath"],
                    arguments["keyword"],
                    arguments.get("context_lines", 2)
                )
            else:
                return {"success": False, "error": f"Unknown tool: {function_name}"}
        except Exception as e:
            return {"success": False, "error": f"Tool execution error: {str(e)}"}

    def reset_conversation(self):
        """Reset conversation history."""
        self.conversation_history = []

    def print_conversation_history(self):
        """Print the conversation history for debugging."""
        print("\n" + "=" * 60)
        print("CONVERSATION HISTORY")
        print("=" * 60)
        for msg in self.conversation_history:
            role = msg["role"].upper()
            print(f"\n[{role}]")
            print(msg["content"][:500] + ("..." if len(msg["content"]) > 500 else ""))


def main():
    """Demo main function."""
    print("\n" + "=" * 60)
    print("LLM File Assistant - Demo")
    print("=" * 60)
    
    try:
        # Initialize assistant
        provider = os.getenv("LLM_PROVIDER", "openai")
        assistant = LLMFileAssistant(provider=provider)
        print(f"\n✓ Initialized {provider} assistant")
        
        # Example queries
        queries = [
            "List all files in the ./sample_resumes directory",
            "Read the first resume file",
            "Search for 'Python' in all resume files"
        ]
        
        for query in queries:
            print(f"\n\n{'=' * 60}")
            print(f"Query: {query}")
            print('=' * 60)
            
            result = assistant.query(query)
            
            if result['success']:
                print(f"\n✓ Query processed successfully ({result['iterations']} iteration(s))")
                print(f"\nResponse:\n{result['response']}")
                
                if result['tool_calls']:
                    print(f"\nTool calls made ({len(result['tool_calls'])}):")
                    for i, call in enumerate(result['tool_calls'], 1):
                        print(f"  {i}. {call['function']}")
            else:
                print(f"\n✗ Error: {result['error']}")
        
        # Interactive mode
        print(f"\n\n{'=' * 60}")
        print("Enter your own queries (type 'exit' to quit):")
        print('=' * 60)
        
        assistant.reset_conversation()
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                if user_input.lower() == 'exit':
                    break
                if not user_input:
                    continue
                
                result = assistant.query(user_input)
                
                if result['success']:
                    print(f"\nAssistant: {result['response']}")
                else:
                    print(f"\nError: {result['error']}")
                    
            except KeyboardInterrupt:
                print("\n\nExiting...")
                break
                
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        print("\nMake sure you have:")
        print("  1. Set LLM_PROVIDER environment variable (openai or anthropic)")
        print("  2. Set API key environment variable (OPENAI_API_KEY or ANTHROPIC_API_KEY)")
        print("  3. Installed required packages: pip install -r requirements.txt")


if __name__ == "__main__":
    main()
