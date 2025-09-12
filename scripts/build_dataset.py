#!/usr/bin/env python3
"""
Build Dataset Script
Processes raw search data to create frequency tables, top 10k queries, and file chunks.
"""

import os
import sys
from pathlib import Path


def get_search_history(filename):
    """Read search history file and return list of queries."""
    data = []
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line in file:
                data.append(line.rstrip('\n'))
        print(f"✓ Loaded {len(data)} queries from search history")
        return data
    except FileNotFoundError:
        print(f"✗ Error: {filename} not found. Please place it in data/raw/")
        sys.exit(2)
    except Exception as e:
        print(f"✗ Error reading {filename}: {e}")
        sys.exit(2)


def frequency(data):
    """Calculate frequency of each query."""
    print("Processing query frequencies...")
    dic = {}
    for query in data:
        if query in dic:
            dic[query] += 1
        else:
            dic[query] = 1
    print(f"✓ Found {len(dic)} unique queries")
    return dic


def counting_sort(dic, total_queries):
    """Sort queries by frequency using counting sort."""
    print("Sorting queries by frequency...")
    maximum = max(dic.values())
    count = [0] * (maximum + 1)
    for value in dic.values():
        count[value] += 1
    
    sorted_items = []
    reverse = {}
    for key, value in dic.items():
        if value not in reverse:
            reverse[value] = []
        reverse[value].append(key)
    
    for value in range(maximum, -1, -1):
        if count[value] > 0:
            for key in reverse[value]:
                sorted_items.append((key, value))
    
    # Create reports directory
    os.makedirs('reports', exist_ok=True)
    
    # Generate top 50 report
    with open('reports/top_50_queries.csv', 'w', encoding='utf-8') as file:
        file.write('rank,query,frequency,probability\n')
        for i in range(min(50, len(sorted_items))):
            query, freq = sorted_items[i]
            prob = freq / total_queries
            file.write(f'{i+1},{query},{freq},{prob:.10e}\n')
    
    print(f"✓ Generated reports/top_50_queries.csv")
    return sorted_items


def first_10000(sorted_items):
    """Extract top 10,000 queries."""
    temp = [item[0] for item in sorted_items]
    return temp[:10000]


def remaining(sorted_items):
    """Extract remaining queries (after top 10k)."""
    temp = [item[0] for item in sorted_items]
    return temp[10000:]


def url_10000(filename, arr):
    """Create top 10k URLs file."""
    print("Processing top 10k URLs...")
    dic = {}
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.rstrip('\n')
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        dic[parts[0].strip()] = parts[1].strip()
    except Exception as e:
        print(f"✗ Error reading {filename}: {e}")
        sys.exit(2)
    
    arr = sorted(arr)
    os.makedirs('data/processed', exist_ok=True)
    
    with open('data/processed/sorted_first_10000_urlssss.txt', 'w', encoding='utf-8') as file:
        for query in arr:
            if query in dic:
                file.write(f"{query}:{dic[query]}\n")
    
    print(f"✓ Created data/processed/sorted_first_10000_urlssss.txt")


def remaining_urls(filename, arr):
    """Create remaining URLs file."""
    print("Processing remaining URLs...")
    dic = {}
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.rstrip('\n')
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        dic[parts[0].strip()] = parts[1].strip()
    except Exception as e:
        print(f"✗ Error reading {filename}: {e}")
        sys.exit(2)
    
    arr = sorted(arr)
    with open('data/processed/sorted_remaining_urlssss.txt', 'w', encoding='utf-8') as file:
        for query in arr:
            if query in dic:
                file.write(f"{query}:{dic[query]}\n")
    
    print(f"✓ Created data/processed/sorted_remaining_urlssss.txt")


def files_chunk(filename):
    """Split remaining URLs into chunked files."""
    print("Creating file chunks...")
    files_name = []
    current_file = None
    os.makedirs('data/urls', exist_ok=True)
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            count = 0
            for line in file:
                line_data = line.strip()
                if ':' in line_data:
                    query_name = line_data.split(':')[0].strip()
                    filename_base = query_name.replace(' ', '_').replace('/', '_')
                    chunk_file = f"{filename_base}.txt"
                    
                    if count % 1000 == 0:
                        if current_file:
                            current_file.close()
                        current_file = open(f"data/urls/{chunk_file}", 'w', encoding='utf-8')
                        files_name.append(filename_base)
                    
                    if current_file:
                        current_file.write(line)
                    count += 1
                    
        if current_file:
            current_file.close()
    except Exception as e:
        print(f"✗ Error processing chunks: {e}")
        sys.exit(2)
    
    with open('data/processed/files_name.txt', 'w', encoding='utf-8') as file:
        for name in files_name:
            file.write(f"{name}\n")
    
    print(f"✓ Created {len(files_name)} chunk files in data/urls/")


def main():
    """Main execution function."""
    print("🔍 Search Engine Dataset Builder")
    print("=" * 40)
    
    # Check for required input files
    search_history_path = 'data/raw/search-history.txt'
    search_results_path = 'data/raw/search-results.txt'
    
    if not os.path.exists(search_history_path):
        print(f"✗ Error: {search_history_path} not found!")
        print("Please place search-history.txt in data/raw/ directory")
        sys.exit(2)
    
    if not os.path.exists(search_results_path):
        print(f"✗ Error: {search_results_path} not found!")
        print("Please place search-results.txt in data/raw/ directory")
        sys.exit(2)
    
    try:
        # Process search history
        queries = get_search_history(search_history_path)
        total_queries = len(queries)
        
        # Calculate frequencies
        frequencies = frequency(queries)
        
        # Sort by frequency
        sorted_items = counting_sort(frequencies, total_queries)
        
        # Split into top 10k and remaining
        top_10k = first_10000(sorted_items)
        remaining_queries = remaining(sorted_items)
        
        print(f"✓ Top 10k queries: {len(top_10k)}")
        print(f"✓ Remaining queries: {len(remaining_queries)}")
        
        # Process URLs
        url_10000(search_results_path, top_10k)
        remaining_urls(search_results_path, remaining_queries)
        
        # Create file chunks
        files_chunk('data/processed/sorted_remaining_urlssss.txt')
        
        print("\n🎉 Dataset build completed successfully!")
        print("\nGenerated files:")
        print("- reports/top_50_queries.csv")
        print("- data/processed/sorted_first_10000_urlssss.txt")
        print("- data/processed/sorted_remaining_urlssss.txt")
        print("- data/processed/files_name.txt")
        print("- data/urls/*.txt (chunk files)")
        
    except Exception as e:
        print(f"✗ Build failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()