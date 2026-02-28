#!/usr/bin/env python3
"""
Demo script for Powered File System Assistant LLM

This script demonstrates the capabilities of both the file system tools
and the LLM integration with sample queries and outputs.

Run this script to see the assistant in action!
"""

import os
import sys
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fs_tools import read_file, list_files, write_file, search_in_file


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print('=' * 70)


def print_result(label, result):
    """Print a formatted result."""
    print(f"\n📋 {label}")
    print("-" * 70)
    
    # Format output based on result type
    if isinstance(result, dict):
        if 'files' in result and isinstance(result['files'], list):
            # File listing result
            print(f"✓ Found {result['filtered_count']} files (of {result['count']} total)")
            for i, file in enumerate(result['files'][:5], 1):  # Show first 5
                print(f"  {i}. {file['name']:30s} | {file['size_kb']:8.2f} KB | {file['modified_date']}")
            if len(result['files']) > 5:
                print(f"  ... and {len(result['files']) - 5} more files")
        
        elif 'matches_count' in result:
            # Search result
            print(f"✓ Found {result['matches_count']} matches")
            for match in result['matches'][:3]:  # Show first 3 matches
                print(f"\n  Line {match['line_number']}: {match['match_line']}")
                print(f"  Context:\n    {match['context'].replace(chr(10), chr(10) + '    ')}")
        
        elif 'bytes_written' in result:
            # Write result
            print(f"✓ Successfully wrote {result['bytes_written']} bytes to {result['filepath']}")
        
        else:
            # Generic result
            print(json.dumps(result, indent=2, default=str)[:500])
    else:
        print(result)


def demo_file_system_tools():
    """Demonstrate file system tools."""
    print_section("PART A: File System Tools Demo")
    
    # 1. List files in sample_resumes directory
    print("\n📍 Demo 1: List all files in sample_resumes directory")
    result = list_files("./sample_resumes")
    print_result("Directory Listing", result)
    
    # 2. List only .txt files
    print("\n\n📍 Demo 2: Filter - Show only .txt files")
    result = list_files("./sample_resumes", ".txt")
    print_result("Filtered File Listing", result)
    
    # 3. Read a resume file
    print("\n\n📍 Demo 3: Read resume file content")
    resume_path = "./sample_resumes/resume_john_doe.txt"
    if os.path.exists(resume_path):
        result = read_file(resume_path)
        if result['success']:
            print(f"\n📋 Resume: {result['metadata']['name']}")
            print("-" * 70)
            print(f"File size: {result['metadata']['size_kb']} KB")
            print(f"Last modified: {result['metadata']['modified_date']}")
            print(f"\nContent preview (first 300 chars):")
            print(result['content'][:300] + "...")
    
    # 4. Search in a file
    print("\n\n📍 Demo 4: Search for 'Python' in resume")
    result = search_in_file(resume_path, "Python")
    print_result("Search Results", result)
    
    # 5. Write a summary file
    print("\n\n📍 Demo 5: Create a summary file")
    summary_content = """# Resume Analysis Summary

This summary demonstrates the write_file functionality.

## Key Skills Found:
- Python: Mentioned in senior level resumes
- JavaScript: Modern web development
- Java: Enterprise applications
- Cloud platforms: AWS, GCP, Azure

## Generated: February 28, 2026
"""
    result = write_file("./output/summary.txt", summary_content)
    print_result("File Creation", result)


def demo_advanced_searches():
    """Demonstrate advanced search capabilities."""
    print_section("Advanced Search Demonstrations")
    
    keywords = ["Python", "AWS", "Kubernetes", "Leadership"]
    
    for keyword in keywords:
        print(f"\n\n📍 Searching for '{keyword}' across resumes...")
        
        list_result = list_files("./sample_resumes", ".txt")
        matches_per_file = {}
        
        for file_info in list_result['files']:
            file_path = file_info['path']
            search_result = search_in_file(file_path, keyword)
            
            if search_result['success'] and search_result['matches_count'] > 0:
                matches_per_file[file_info['name']] = search_result['matches_count']
        
        if matches_per_file:
            print(f"\n✓ Found '{keyword}' in {len(matches_per_file)} resume(s):")
            for filename in sorted(matches_per_file, 
                                  key=lambda x: matches_per_file[x], 
                                  reverse=True):
                count = matches_per_file[filename]
                print(f"  • {filename:40s} → {count} mention(s)")
        else:
            print(f"✗ '{keyword}' not found in any resumes")


def demo_comparative_analysis():
    """Demonstrate comparative analysis."""
    print_section("Comparative Analysis Demo")
    
    print("\n📍 Comparing Python expertise across candidates...")
    
    list_result = list_files("./sample_resumes", ".txt")
    candidates = []
    
    for file_info in list_result['files']:
        file_path = file_info['path']
        read_result = read_file(file_path)
        search_result = search_in_file(file_path, "Python")
        
        candidates.append({
            'name': file_info['name'].replace('resume_', '').replace('.txt', ''),
            'python_mentions': search_result['matches_count'],
            'total_size_kb': file_info['size_kb']
        })
    
    # Sort by Python mentions
    candidates.sort(key=lambda x: x['python_mentions'], reverse=True)
    
    print("\nCandidates ranked by Python experience mentions:")
    for i, candidate in enumerate(candidates[:5], 1):
        print(f"{i}. {candidate['name']:30s} → {candidate['python_mentions']} mentions")


def demo_batch_operations():
    """Demonstrate batch file operations."""
    print_section("Batch Operations Demo")
    
    print("\n📍 Processing all resumes and creating analysis...")
    
    list_result = list_files("./sample_resumes", ".txt")
    analysis = []
    
    print(f"\nAnalyzing {list_result['filtered_count']} resumes...\n")
    
    for idx, file_info in enumerate(list_result['files'], 1):
        file_path = file_info['path']
        read_result = read_file(file_path)
        
        if read_result['success']:
            content = read_result['content']
            
            # Extract key information
            years_match = search_in_file(file_path, "year")
            skills_keywords = ['Python', 'Java', 'JavaScript', 'AWS', 'Kubernetes']
            skills_found = []
            
            for skill in skills_keywords:
                result = search_in_file(file_path, skill)
                if result['matches_count'] > 0:
                    skills_found.append(skill)
            
            analysis.append({
                'candidate': file_info['name'].replace('resume_', '').replace('.txt', ''),
                'file_size_kb': file_info['size_kb'],
                'skills': skills_found,
                'skill_count': len(skills_found)
            })
            
            print(f"  ✓ {idx}. {file_info['name']:40s} → {len(skills_found)} skills found")
    
    # Sort by skill count
    analysis.sort(key=lambda x: x['skill_count'], reverse=True)
    
    print(f"\n\nTop candidates by skills mentioned:")
    for i, candidate in enumerate(analysis[:5], 1):
        print(f"{i}. {candidate['candidate']:30s} | {candidate['skill_count']} skills | {candidate['skills']}")


def demo_summary_generation():
    """Generate and save a summary report."""
    print_section("Summary Report Generation")
    
    print("\n📍 Generating comprehensive analysis report...\n")
    
    list_result = list_files("./sample_resumes", ".txt")
    
    # Build report
    report = []
    report.append("# Powered File System Assistant - Analysis Report")
    report.append(f"\nGenerated: February 28, 2026")
    report.append(f"Total Resumes Analyzed: {list_result['filtered_count']}\n")
    report.append("## File Information")
    report.append("-" * 50)
    
    total_size = 0
    for file_info in list_result['files']:
        report.append(f"- {file_info['name']:40s} {file_info['size_kb']:8.2f} KB")
        total_size += file_info['size_kb']
    
    report.append(f"\nTotal Storage: {total_size:.2f} KB")
    
    # Skill analysis
    report.append("\n\n## Skill Analysis")
    report.append("-" * 50)
    
    skill_frequency = {}
    skills_to_search = ['Python', 'Java', 'JavaScript', 'AWS', 'Kubernetes', 'Docker', 'React', 'SQL']
    
    for skill in skills_to_search:
        count = 0
        for file_info in list_result['files']:
            result = search_in_file(file_info['path'], skill)
            if result['matches_count'] > 0:
                count += 1
        if count > 0:
            skill_frequency[skill] = count
    
    # Sort by frequency
    for skill, count in sorted(skill_frequency.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / list_result['filtered_count']) * 100
        report.append(f"- {skill:20s} Found in {count:2d} candidate(s) ({percentage:5.1f}%)")
    
    report.append("\n\n## Recommendations")
    report.append("-" * 50)
    report.append("1. Most sought skill: " + (max(skill_frequency, key=skill_frequency.get) if skill_frequency else "N/A"))
    report.append("2. Diverse skill set present across team")
    report.append("3. Strong Python expertise in senior positions")
    report.append("4. Cloud platform experience growing")
    
    # Write report
    report_content = "\n".join(report)
    
    result = write_file("./output/analysis_report.txt", report_content)
    
    if result['success']:
        print("✓ Report generated successfully!")
        print(f"  Location: {result['filepath']}")
        print(f"  Size: {result['bytes_written']} bytes")
        print("\nReport Preview:")
        print("-" * 70)
        print(report_content[:500] + "\n...")
    else:
        print(f"✗ Error generating report: {result['error']}")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 70)
    print("  POWERED FILE SYSTEM ASSISTANT - LLM DEMO")
    print("=" * 70)
    print("\nThis demo showcases the capabilities of the File System Assistant")
    print("including reading files, listing directories, searching content, and more.")
    
    try:
        # Demo 1: File System Tools
        demo_file_system_tools()
        
        # Demo 2: Advanced Searches
        demo_advanced_searches()
        
        # Demo 3: Comparative Analysis
        demo_comparative_analysis()
        
        # Demo 4: Batch Operations
        demo_batch_operations()
        
        # Demo 5: Summary Generation
        demo_summary_generation()
        
        # Final Summary
        print_section("DEMO COMPLETE")
        print("\n✅ All demonstrations completed successfully!")
        print("\n📁 Generated files:")
        print("   • ./output/summary.txt")
        print("   • ./output/analysis_report.txt")
        
        print("\n📚 Next Steps:")
        print("   1. Set your LLM API key (OPENAI_API_KEY or ANTHROPIC_API_KEY)")
        print("   2. Run: python llm_file_assistant.py")
        print("   3. Try natural language queries like:")
        print("      - 'List all candidates with Python experience'")
        print("      - 'Who has the most cloud experience?'")
        print("      - 'Create a summary of DevOps specialists'")
        
        print("\n" + "=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during demo: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
