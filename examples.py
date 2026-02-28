"""
Usage Examples and Integration Patterns

This file demonstrates various ways to use the File System Assistant
and LLM integration in your own projects.
"""

# ==============================================================================
# PART 1: BASIC FILE SYSTEM OPERATIONS
# ==============================================================================

# Example 1: Simple File Reading
def example_read_single_file():
    """Read a single file and display its content."""
    from fs_tools import read_file
    
    result = read_file("./sample_resumes/resume_john_doe.txt")
    
    if result['success']:
        print(f"File: {result['metadata']['name']}")
        print(f"Size: {result['metadata']['size_kb']} KB")
        print(f"Modified: {result['metadata']['modified_date']}")
        print(f"\nContent:\n{result['content']}")
    else:
        print(f"Error: {result['error']}")


# Example 2: List and Filter Files
def example_list_files():
    """List files with extension filtering."""
    from fs_tools import list_files
    
    # List all files
    all_files = list_files("./sample_resumes")
    print(f"Total files: {all_files['count']}")
    
    # List only text files
    txt_files = list_files("./sample_resumes", ".txt")
    print(f"Text files: {txt_files['filtered_count']}")
    
    for file_info in txt_files['files']:
        print(f"  - {file_info['name']:<40} {file_info['size_kb']:>8.2f} KB")


# Example 3: Search Across Files
def example_search_keyword():
    """Search for a keyword across multiple files."""
    from fs_tools import list_files, search_in_file
    
    keyword = "Python"
    files = list_files("./sample_resumes", ".txt")
    
    print(f"\nSearching for '{keyword}' in {files['count']} files...\n")
    
    for file_info in files['files']:
        result = search_in_file(file_info['path'], keyword)
        
        if result['matches_count'] > 0:
            print(f"✓ {file_info['name']}: {result['matches_count']} match(es)")
        else:
            print(f"✗ {file_info['name']}: No matches")


# ==============================================================================
# PART 2: ADVANCED FILE OPERATIONS
# ==============================================================================

# Example 4: Batch Processing
def example_batch_processing():
    """Process all files in a directory."""
    from fs_tools import list_files, read_file
    
    files = list_files("./sample_resumes", ".txt")
    analysis = {}
    
    for file_info in files['files']:
        result = read_file(file_info['path'])
        
        if result['success']:
            # Extract basic statistics
            content = result['content']
            lines = len(content.split('\n'))
            words = len(content.split())
            
            analysis[file_info['name']] = {
                'size_kb': file_info['size_kb'],
                'lines': lines,
                'words': words
            }
    
    # Print analysis
    for filename, stats in analysis.items():
        print(f"{filename}: {stats['lines']} lines, {stats['words']} words")


# Example 5: Create Analysis Report
def example_create_report():
    """Generate and save an analysis report."""
    from fs_tools import list_files, search_in_file, write_file
    
    # Analyze files
    files = list_files("./sample_resumes", ".txt")
    
    # Count skill mentions
    skills = {}
    for skill in ["Python", "Java", "AWS", "Docker", "Kubernetes"]:
        count = 0
        for file_info in files['files']:
            result = search_in_file(file_info['path'], skill)
            if result['matches_count'] > 0:
                count += 1
        skills[skill] = count
    
    # Create report
    report_lines = [
        "# Skills Analysis Report",
        f"\nTotal resumes analyzed: {files['count']}",
        "\n## Skills Distribution:",
    ]
    
    for skill, count in sorted(skills.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / files['count']) * 100
        report_lines.append(f"- {skill}: {count} resumes ({percentage:.1f}%)")
    
    report_content = "\n".join(report_lines)
    
    # Save report
    result = write_file("./output/skills_report.txt", report_content)
    
    if result['success']:
        print(f"Report saved: {result['filepath']}")
        print(f"Bytes written: {result['bytes_written']}")


# Example 6: Comparative Analysis
def example_comparison():
    """Compare characteristics across files."""
    from fs_tools import list_files, search_in_file
    
    files = list_files("./sample_resumes", ".txt")
    
    # Score each candidate
    candidates = []
    
    for file_info in files['files']:
        skills_found = 0
        
        for skill in ["Python", "JavaScript", "AWS", "Leadership"]:
            result = search_in_file(file_info['path'], skill)
            skills_found += result['matches_count']
        
        candidates.append({
            'name': file_info['name'].replace('resume_', '').replace('.txt', ''),
            'score': skills_found,
            'file_size': file_info['size_kb']
        })
    
    # Sort and display
    candidates.sort(key=lambda x: x['score'], reverse=True)
    
    print("\nTop Candidates by Skills:")
    for i, candidate in enumerate(candidates[:3], 1):
        print(f"{i}. {candidate['name']}: Score {candidate['score']}")


# ==============================================================================
# PART 3: LLM INTEGRATION EXAMPLES
# ==============================================================================

# Example 7: Basic LLM Query
def example_llm_basic_query():
    """Execute a basic LLM query."""
    from llm_file_assistant import LLMFileAssistant
    
    try:
        # Initialize assistant
        assistant = LLMFileAssistant(provider="openai")
        
        # Make a query
        result = assistant.query("List all files in the sample_resumes folder")
        
        if result['success']:
            print(f"Response: {result['response']}")
            print(f"Tool calls: {len(result['tool_calls'])}")
        else:
            print(f"Error: {result['error']}")
            
    except Exception as e:
        print(f"LLM not available: {str(e)}")


# Example 8: Multi-step LLM Query
def example_llm_complex_query():
    """Execute a complex query requiring multiple tool calls."""
    from llm_file_assistant import LLMFileAssistant
    
    try:
        assistant = LLMFileAssistant(provider="openai")
        
        query = """
        Read all resume files in sample_resumes directory and tell me:
        1. How many candidates have Python experience?
        2. Who has the most cloud platform experience?
        3. What are the most common skills?
        """
        
        result = assistant.query(query)
        
        if result['success']:
            print("Assistant Analysis:")
            print(result['response'])
            print(f"\nTools used: {result['iterations']} iteration(s)")
            
            for i, call in enumerate(result['tool_calls'], 1):
                print(f"  Step {i}: {call['function']}")
        else:
            print(f"Error: {result['error']}")
            
    except Exception as e:
        print(f"LLM not available: {str(e)}")


# Example 9: Conversation Mode
def example_llm_conversation():
    """Interactive conversation with LLM."""
    from llm_file_assistant import LLMFileAssistant
    
    try:
        assistant = LLMFileAssistant(provider="openai")
        
        queries = [
            "What files are in the sample_resumes folder?",
            "Read John Doe's resume",
            "Does he have Python experience?",
            "Compare his experience with Jane Smith"
        ]
        
        for query in queries:
            print(f"\nUser: {query}")
            
            result = assistant.query(query)
            
            if result['success']:
                print(f"Assistant: {result['response'][:200]}...")
            else:
                print(f"Error: {result['error']}")
                break
                
    except Exception as e:
        print(f"LLM not available: {str(e)}")


# ==============================================================================
# PART 4: CUSTOM WORKFLOWS
# ==============================================================================

# Example 10: Resume Screening Workflow
def example_resume_screening():
    """Custom workflow for resume screening."""
    from fs_tools import list_files, search_in_file
    
    # Define screening criteria
    required_skills = ["Python", "Leadership"]
    nice_to_have = ["AWS", "Docker"]
    
    files = list_files("./sample_resumes", ".txt")
    candidates = {}
    
    # Score candidates
    for file_info in files['files']:
        score = 0
        has_required = True
        
        # Check required skills
        for skill in required_skills:
            result = search_in_file(file_info['path'], skill)
            if result['matches_count'] > 0:
                score += 10
            else:
                has_required = False
        
        # Check nice-to-have skills
        for skill in nice_to_have:
            result = search_in_file(file_info['path'], skill)
            if result['matches_count'] > 0:
                score += 5
        
        candidates[file_info['name']] = {
            'score': score,
            'qualified': has_required
        }
    
    # Display results
    print("\n=== Resume Screening Results ===\n")
    print("✅ Qualified Candidates:")
    for name, info in candidates.items():
        if info['qualified']:
            print(f"  {name}: Score {info['score']}")
    
    print("\n❌ Unqualified Candidates:")
    for name, info in candidates.items():
        if not info['qualified']:
            print(f"  {name}: Score {info['score']}")


# Example 11: Skill Matrix Generation
def example_skill_matrix():
    """Generate a skill matrix across all resumes."""
    from fs_tools import list_files, search_in_file
    
    skills = [
        "Python", "Java", "JavaScript", "Go",
        "AWS", "GCP", "Azure",
        "Docker", "Kubernetes",
        "Machine Learning", "Leadership"
    ]
    
    files = list_files("./sample_resumes", ".txt")
    
    # Create matrix
    matrix = {}
    for file_info in files['files']:
        candidate_name = file_info['name'].replace('resume_', '').replace('.txt', '')
        matrix[candidate_name] = {}
        
        for skill in skills:
            result = search_in_file(file_info['path'], skill)
            matrix[candidate_name][skill] = result['matches_count'] > 0
    
    # Display matrix
    print("\n=== Skills Matrix ===\n")
    print(f"{'Candidate':<30}", end="")
    for skill in skills[:6]:  # Show first 6 skills
        print(f"{skill:>15}", end="")
    print()
    print("-" * 120)
    
    for candidate, skills_dict in matrix.items():
        print(f"{candidate:<30}", end="")
        for skill in skills[:6]:
            status = "✓" if skills_dict[skill] else "-"
            print(f"{status:>15}", end="")
        print()


# ==============================================================================
# PART 5: INTEGRATION WITH EXTERNAL SYSTEMS
# ==============================================================================

# Example 12: Export to JSON
def example_export_json():
    """Export analysis to JSON format."""
    import json
    from fs_tools import list_files, read_file
    
    files = list_files("./sample_resumes")
    
    # Collect data
    data = {
        'timestamp': '2026-02-28',
        'total_files': files['count'],
        'files': []
    }
    
    for file_info in files['files'][:3]:  # First 3 files
        read_result = read_file(file_info['path'])
        
        if read_result['success']:
            data['files'].append({
                'name': file_info['name'],
                'size_kb': file_info['size_kb'],
                'modified': file_info['modified_date'],
                'preview': read_result['content'][:100]
            })
    
    # Save JSON
    with open('./output/analysis.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print("Data exported to analysis.json")


# Example 13: Database Integration Pattern
def example_database_pattern():
    """Pattern for database integration."""
    from fs_tools import list_files, read_file
    
    files = list_files("./sample_resumes")
    
    # Prepare data for database
    records = []
    for file_info in files['files']:
        read_result = read_file(file_info['path'])
        
        if read_result['success']:
            record = {
                'filename': file_info['name'],
                'size_bytes': file_info['size_bytes'],
                'modified_date': file_info['modified_date'],
                'content_preview': read_result['content'][:200],
                'word_count': len(read_result['content'].split())
            }
            records.append(record)
    
    # These records can be inserted into a database
    print(f"Prepared {len(records)} records for database insertion")
    return records


# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("File System Assistant - Usage Examples")
    print("=" * 70)
    
    print("\n1. Simple File Reading:")
    print("-" * 70)
    try:
        example_read_single_file()
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n\n2. File Listing:")
    print("-" * 70)
    try:
        example_list_files()
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n\n3. Keyword Search:")
    print("-" * 70)
    try:
        example_search_keyword()
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n\n4. Resume Screening:")
    print("-" * 70)
    try:
        example_resume_screening()
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n\n5. Skills Matrix:")
    print("-" * 70)
    try:
        example_skill_matrix()
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n\n✅ Examples completed!")
    print("\nFor LLM examples, ensure API key is set and run:")
    print("  set OPENAI_API_KEY=your_key")
    print("  python -c 'from examples import example_llm_basic_query; example_llm_basic_query()'")
