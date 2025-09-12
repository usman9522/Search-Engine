#!/usr/bin/env python3
"""
Search Query Server
Serves queries from BST (memory) or file storage with timing information.
"""

import os
import sys
import time
import argparse
from pathlib import Path


class Node:
    """BST Node for storing query and URL data."""
    def __init__(self, query, url):
        self.query = query
        self.url = url
        self.left = None
        self.right = None


class BST:
    """Binary Search Tree for efficient query lookup."""
    
    def __init__(self):
        self.root = None
    
    def build_tree(self, sorted_list):
        """Build balanced BST from sorted list."""
        self.root = self._build_tree_recursive(sorted_list, 0, len(sorted_list) - 1)
    
    def _build_tree_recursive(self, sorted_list, start, end):
        """Recursively build balanced BST."""
        if start > end:
            return None
        
        mid = (start + end) // 2
        line = sorted_list[mid].strip()
        
        if ':' not in line:
            return None
            
        parts = line.split(':', 1)
        if len(parts) != 2:
            return None
            
        query, url = parts[0].strip(), parts[1].strip()
        node = Node(query, url)
        
        node.left = self._build_tree_recursive(sorted_list, start, mid - 1)
        node.right = self._build_tree_recursive(sorted_list, mid + 1, end)
        return node
    
    def search(self, query):
        """Search for query in BST."""
        return self._search_recursive(self.root, query)
    
    def _search_recursive(self, node, query):
        """Recursively search BST."""
        if node is None:
            return None
        elif query == node.query:
            return node.url
        elif query < node.query:
            return self._search_recursive(node.left, query)
        else:
            return self._search_recursive(node.right, query)
    
    def search_in_files(self, query):
        """Search for query in file chunks."""
        files_name_path = 'data/processed/files_name.txt'
        
        if not os.path.exists(files_name_path):
            return None
        
        try:
            files_name = []
            with open(files_name_path, 'r', encoding='utf-8') as file:
                for line in file:
                    files_name.append(line.strip())
            
            # Search through file chunks
            for i in range(len(files_name)):
                if i < len(files_name) - 1:
                    # Check if query falls in this chunk's range
                    if query >= files_name[i] and query < files_name[i + 1]:
                        return self._search_in_file(files_name[i], query)
                else:
                    # Last chunk - check if query >= last file's starting query
                    if query >= files_name[i]:
                        return self._search_in_file(files_name[i], query)
            
            return None
            
        except Exception as e:
            print(f"Error searching files: {e}")
            return None
    
    def _search_in_file(self, filename_base, query):
        """Search for query in specific file."""
        file_path = f"data/urls/{filename_base}.txt"
        
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                for line in file:
                    line = line.strip()
                    if ':' in line:
                        parts = line.split(':', 1)
                        if len(parts) == 2 and parts[0].strip() == query:
                            return parts[1].strip()
            return None
        except Exception:
            return None


def load_bst():
    """Load and build BST from top 10k queries."""
    bst_file = 'data/processed/sorted_first_10000_urlssss.txt'
    
    if not os.path.exists(bst_file):
        print(f"✗ Error: {bst_file} not found!")
        print("Please run 'python scripts/build_dataset.py' first")
        sys.exit(2)
    
    try:
        bst = BST()
        sorted_list = []
        
        with open(bst_file, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.strip()
                if line:
                    sorted_list.append(line)
        
        bst.build_tree(sorted_list)
        return bst
        
    except Exception as e:
        print(f"✗ Error loading BST: {e}")
        sys.exit(2)


def search_query(bst, query, show_timing=True):
    """Search for a query and return results with timing."""
    start_time = time.time()
    
    # Try memory first (BST)
    result = bst.search(query)
    if result:
        end_time = time.time()
        response_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        if show_timing:
            print(f"Output: {result}")
            print("URLs Read From: memory")
            print(f"Response Time: {response_time:.3f}ms")
        else:
            print(f"Output: {result}")
            print("URLs Read From: memory")
        
        return True, "memory", response_time
    
    # Try file storage
    result = bst.search_in_files(query)
    end_time = time.time()
    response_time = (end_time - start_time) * 1000
    
    if result:
        if show_timing:
            print(f"Output: {result}")
            print("URLs Read From: file")
            print(f"Response Time: {response_time:.3f}ms")
        else:
            print(f"Output: {result}")
            print("URLs Read From: file")
        
        return True, "file", response_time
    else:
        if show_timing:
            print("Query not found")
            print(f"Response Time: {response_time:.3f}ms")
        else:
            print("Query not found")
        
        return False, None, response_time


def interactive_mode(bst):
    """Run interactive query mode."""
    print("🔍 Interactive Search Mode")
    print("Enter queries to search (Ctrl+C to exit)")
    print("=" * 40)
    
    try:
        while True:
            query = input("Please enter the search query: ").strip()
            if not query:
                continue
            
            found, source, timing = search_query(bst, query)
            print()  # Add spacing between queries
            
    except KeyboardInterrupt:
        print("\n\nGoodbye! 👋")
        sys.exit(0)
    except EOFError:
        print("\nGoodbye! 👋")
        sys.exit(0)


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Search Engine Query Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python serve_query.py                    # Interactive mode
  python serve_query.py "python"           # Single query
  python serve_query.py --query "data"     # Single query (explicit)
        """
    )
    
    parser.add_argument(
        'query', 
        nargs='?', 
        help='Query to search for (non-interactive mode)'
    )
    parser.add_argument(
        '--query', '-q',
        help='Query to search for (alternative syntax)'
    )
    parser.add_argument(
        '--no-timing',
        action='store_true',
        help='Disable timing information'
    )
    
    args = parser.parse_args()
    
    # Determine query and mode
    query_to_search = args.query or args.query
    show_timing = not args.no_timing
    
    try:
        # Load BST
        print("Loading search engine...")
        bst = load_bst()
        print("✓ Search engine ready!\n")
        
        if query_to_search:
            # Non-interactive mode
            found, source, timing = search_query(bst, query_to_search, show_timing)
            sys.exit(0 if found else 1)
        else:
            # Interactive mode
            interactive_mode(bst)
            
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()