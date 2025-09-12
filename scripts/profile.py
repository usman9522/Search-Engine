#!/usr/bin/env python3
"""
Performance Profiling Script
Profiles query performance for memory vs file storage.
"""

import os
import sys
import time
import csv
import random
import argparse
from pathlib import Path

# Import from serve_query module
try:
    from serve_query import load_bst, search_query
except ImportError:
    # If running standalone, define minimal BST loading
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from serve_query import load_bst, search_query


def get_sample_queries():
    """Get sample queries for profiling."""
    memory_queries = []
    file_queries = []
    
    # Get memory queries (top 10k)
    memory_file = 'data/processed/sorted_first_10000_urlssss.txt'
    if os.path.exists(memory_file):
        with open(memory_file, 'r', encoding='utf-8') as f:
            for line in f:
                if ':' in line:
                    query = line.split(':', 1)[0].strip()
                    memory_queries.append(query)
    
    # Get file queries (remaining)
    remaining_file = 'data/processed/sorted_remaining_urlssss.txt'
    if os.path.exists(remaining_file):
        with open(remaining_file, 'r', encoding='utf-8') as f:
            for line in f:
                if ':' in line:
                    query = line.split(':', 1)[0].strip()
                    file_queries.append(query)
    
    return memory_queries, file_queries


def profile_queries(bst, queries, query_type, num_queries):
    """Profile a set of queries."""
    if len(queries) < num_queries:
        print(f"⚠️  Warning: Only {len(queries)} {query_type} queries available, requested {num_queries}")
        num_queries = len(queries)
    
    # Randomly sample queries
    sample_queries = random.sample(queries, num_queries)
    results = []
    
    print(f"Profiling {num_queries} {query_type} queries...")
    
    for i, query in enumerate(sample_queries, 1):
        print(f"  {i}/{num_queries}: {query[:30]}{'...' if len(query) > 30 else ''}")
        
        # Perform multiple runs for more accurate timing
        times = []
        for _ in range(3):
            start_time = time.time()
            
            if query_type == "memory":
                result = bst.search(query)
                source = "memory" if result else "not_found"
            else:
                # For file queries, check memory first, then files
                result = bst.search(query)
                if result:
                    source = "memory"  # Query was promoted to memory
                else:
                    result = bst.search_in_files(query)
                    source = "file" if result else "not_found"
            
            end_time = time.time()
            response_time = (end_time - start_time) * 1000  # Convert to ms
            times.append(response_time)
        
        # Use median time to reduce noise
        avg_time = sorted(times)[1]  # Median of 3 runs
        
        results.append({
            'query_type': query_type,
            'query': query,
            'response_time_ms': f"{avg_time:.6f}",
            'source': source
        })
    
    return results


def generate_report(all_results, output_file):
    """Generate CSV report from profiling results."""
    os.makedirs('reports', exist_ok=True)
    
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['query_type', 'query', 'response_time_ms', 'source']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for result in all_results:
            writer.writerow(result)
    
    print(f"✓ Profiling report saved to {output_file}")


def print_summary(all_results):
    """Print profiling summary statistics."""
    memory_times = []
    file_times = []
    
    for result in all_results:
        response_time = float(result['response_time_ms'])
        if result['query_type'] == 'memory':
            memory_times.append(response_time)
        else:
            file_times.append(response_time)
    
    print("\n📊 Profiling Summary")
    print("=" * 40)
    
    if memory_times:
        print(f"Memory Queries ({len(memory_times)} samples):")
        print(f"  Average: {sum(memory_times)/len(memory_times):.3f}ms")
        print(f"  Min:     {min(memory_times):.3f}ms")
        print(f"  Max:     {max(memory_times):.3f}ms")
        if len(memory_times) >= 2:
            sorted_times = sorted(memory_times)
            p95_idx = int(len(sorted_times) * 0.95)
            print(f"  95th %:  {sorted_times[p95_idx]:.3f}ms")
    
    if file_times:
        print(f"\nFile Queries ({len(file_times)} samples):")
        print(f"  Average: {sum(file_times)/len(file_times):.3f}ms")
        print(f"  Min:     {min(file_times):.3f}ms")
        print(f"  Max:     {max(file_times):.3f}ms")
        if len(file_times) >= 2:
            sorted_times = sorted(file_times)
            p95_idx = int(len(sorted_times) * 0.95)
            print(f"  95th %:  {sorted_times[p95_idx]:.3f}ms")
    
    if memory_times and file_times:
        avg_memory = sum(memory_times) / len(memory_times)
        avg_file = sum(file_times) / len(file_times)
        speedup = avg_file / avg_memory if avg_memory > 0 else 0
        print(f"\nSpeedup Factor: {speedup:.1f}x (file queries are {speedup:.1f}x slower)")


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description="Search Engine Performance Profiler",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python profile.py                                    # Default: 10 memory, 10 file
  python profile.py --memory-queries 20 --file-queries 20    # Custom counts
  python profile.py --output my_profile.csv                 # Custom output file
        """
    )
    
    parser.add_argument(
        '--memory-queries', '-m',
        type=int,
        default=10,
        help='Number of memory queries to profile (default: 10)'
    )
    parser.add_argument(
        '--file-queries', '-f',
        type=int,
        default=10,
        help='Number of file queries to profile (default: 10)'
    )
    parser.add_argument(
        '--output', '-o',
        default='reports/profiling_results.csv',
        help='Output CSV file (default: reports/profiling_results.csv)'
    )
    parser.add_argument(
        '--seed',
        type=int,
        help='Random seed for reproducible results'
    )
    
    args = parser.parse_args()
    
    # Set random seed if provided
    if args.seed:
        random.seed(args.seed)
        print(f"Using random seed: {args.seed}")
    
    print("🚀 Search Engine Performance Profiler")
    print("=" * 40)
    
    try:
        # Load BST
        print("Loading search engine...")
        bst = load_bst()
        print("✓ Search engine loaded")
        
        # Get sample queries
        print("Loading sample queries...")
        memory_queries, file_queries = get_sample_queries()
        print(f"✓ Found {len(memory_queries)} memory queries, {len(file_queries)} file queries")
        
        if len(memory_queries) == 0:
            print("✗ No memory queries found! Please run build_dataset.py first.")
            sys.exit(2)
        
        if len(file_queries) == 0:
            print("⚠️  No file queries found - all queries may be in memory")
        
        all_results = []
        
        # Profile memory queries
        if args.memory_queries > 0 and len(memory_queries) > 0:
            memory_results = profile_queries(bst, memory_queries, "memory", args.memory_queries)
            all_results.extend(memory_results)
        
        # Profile file queries  
        if args.file_queries > 0 and len(file_queries) > 0:
            file_results = profile_queries(bst, file_queries, "file", args.file_queries)
            all_results.extend(file_results)
        
        if not all_results:
            print("✗ No profiling results generated")
            sys.exit(1)
        
        # Generate report
        generate_report(all_results, args.output)
        
        # Print summary
        print_summary(all_results)
        
        print(f"\n🎉 Profiling completed! Results saved to {args.output}")
        
    except Exception as e:
        print(f"✗ Profiling failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()