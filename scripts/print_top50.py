#!/usr/bin/env python3
"""
Top 50 Queries Report Generator
Generates and displays the top 50 most frequent queries with probabilities.
"""

import os
import sys
import csv
from pathlib import Path


def load_query_data():
    """Load query frequency data."""
    # First try to load from existing top 50 file
    top_50_file = 'reports/top_50_queries.csv'
    
    if os.path.exists(top_50_file):
        print("✓ Loading existing top 50 queries report...")
        queries = []
        try:
            with open(top_50_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    queries.append({
                        'rank': int(row['rank']),
                        'query': row['query'],
                        'frequency': int(row['frequency']),
                        'probability': float(row['probability'])
                    })
            return queries
        except Exception as e:
            print(f"Error reading existing report: {e}")
    
    # If no existing report, try to generate from processed data
    print("No existing report found. Attempting to generate from raw data...")
    
    # Check if we have search history data
    search_history_path = 'data/raw/search-history.txt'
    if not os.path.exists(search_history_path):
        print(f"✗ Error: {search_history_path} not found!")
        print("Please run 'python scripts/build_dataset.py' first")
        sys.exit(2)
    
    # Load and process search history
    try:
        queries_count = {}
        total_queries = 0
        
        with open(search_history_path, 'r', encoding='utf-8') as f:
            for line in f:
                query = line.strip()
                if query:
                    queries_count[query] = queries_count.get(query, 0) + 1
                    total_queries += 1
        
        # Sort by frequency
        sorted_queries = sorted(queries_count.items(), key=lambda x: (-x[1], x[0]))
        
        # Take top 50
        top_50 = []
        for i, (query, freq) in enumerate(sorted_queries[:50], 1):
            prob = freq / total_queries
            top_50.append({
                'rank': i,
                'query': query,
                'frequency': freq,
                'probability': prob
            })
        
        # Save to CSV
        os.makedirs('reports', exist_ok=True)
        with open(top_50_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['rank', 'query', 'frequency', 'probability'])
            writer.writeheader()
            for item in top_50:
                writer.writerow(item)
        
        print(f"✓ Generated new report: {top_50_file}")
        return top_50
        
    except Exception as e:
        print(f"✗ Error generating report: {e}")
        sys.exit(1)


def print_formatted_table(queries, show_all=False):
    """Print a nicely formatted table of queries."""
    # Determine how many to show
    display_count = len(queries) if show_all else min(50, len(queries))
    
    print(f"\n📊 Top {display_count} Search Queries")
    print("=" * 80)
    
    # Print header
    print(f"{'Rank':<6} {'Query':<30} {'Frequency':<12} {'Probability':<15} {'Percentage':<10}")
    print("-" * 80)
    
    # Print data rows
    for i in range(display_count):
        query_data = queries[i]
        rank = query_data['rank']
        query = query_data['query']
        frequency = query_data['frequency']
        probability = query_data['probability']
        percentage = probability * 100
        
        # Truncate long queries
        display_query = query[:27] + "..." if len(query) > 30 else query
        
        print(f"{rank:<6} {display_query:<30} {frequency:<12} {probability:<15.8e} {percentage:<10.6f}%")
    
    print("-" * 80)
    print(f"Total queries shown: {display_count}")


def print_summary_stats(queries):
    """Print summary statistics."""
    if not queries:
        return
    
    total_freq = sum(q['frequency'] for q in queries)
    total_prob = sum(q['probability'] for q in queries)
    
    print(f"\n📈 Summary Statistics")
    print("=" * 40)
    print(f"Top {len(queries)} queries:")
    print(f"  Total frequency: {total_freq:,}")
    print(f"  Total probability: {total_prob:.6f} ({total_prob*100:.2f}%)")
    print(f"  Average frequency: {total_freq/len(queries):.1f}")
    print(f"  Most frequent: '{queries[0]['query']}' ({queries[0]['frequency']} times)")
    print(f"  Least frequent: '{queries[-1]['query']}' ({queries[-1]['frequency']} times)")
    
    # Frequency distribution
    freq_ranges = {
        "Very High (>50)": len([q for q in queries if q['frequency'] > 50]),
        "High (26-50)": len([q for q in queries if 26 <= q['frequency'] <= 50]),
        "Medium (11-25)": len([q for q in queries if 11 <= q['frequency'] <= 25]),
        "Low (1-10)": len([q for q in queries if 1 <= q['frequency'] <= 10])
    }
    
    print(f"\nFrequency Distribution:")
    for range_name, count in freq_ranges.items():
        if count > 0:
            percentage = (count / len(queries)) * 100
            print(f"  {range_name}: {count} queries ({percentage:.1f}%)")


def export_detailed_report(queries, filename=None):
    """Export detailed report to CSV."""
    if filename is None:
        filename = 'reports/top_50_queries_detailed.csv'
    
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'rank', 'query', 'frequency', 'probability', 'percentage'
            ])
            writer.writeheader()
            
            for query_data in queries:
                writer.writerow({
                    'rank': query_data['rank'],
                    'query': query_data['query'],
                    'frequency': query_data['frequency'],
                    'probability': query_data['probability'],
                    'percentage': query_data['probability'] * 100
                })
        
        print(f"✓ Detailed report exported to {filename}")
        
    except Exception as e:
        print(f"✗ Error exporting detailed report: {e}")


def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Top 50 Queries Report Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python print_top50.py                    # Show top 50 in table format
  python print_top50.py --csv-only         # Only generate CSV, no table
  python print_top50.py --detailed         # Export detailed CSV report
  python print_top50.py --all              # Show all available queries
        """
    )
    
    parser.add_argument(
        '--csv-only',
        action='store_true',
        help='Only generate CSV file, do not print table'
    )
    parser.add_argument(
        '--detailed',
        action='store_true',
        help='Export detailed CSV report with percentages'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Show all available queries (not just top 50)'
    )
    parser.add_argument(
        '--output', '-o',
        help='Custom output CSV filename'
    )
    
    args = parser.parse_args()
    
    print("📋 Top 50 Queries Report Generator")
    print("=" * 40)
    
    try:
        # Load query data
        queries = load_query_data()
        
        if not queries:
            print("✗ No query data available")
            sys.exit(1)
        
        print(f"✓ Loaded {len(queries)} queries")
        
        # Print table unless csv-only mode
        if not args.csv_only:
            print_formatted_table(queries, show_all=args.all)
            print_summary_stats(queries)
        
        # Export detailed report if requested
        if args.detailed:
            output_file = args.output or 'reports/top_50_queries_detailed.csv'
            export_detailed_report(queries, output_file)
        
        # Confirm main CSV exists
        main_csv = 'reports/top_50_queries.csv'
        if os.path.exists(main_csv):
            print(f"\n✓ Main report available at: {main_csv}")
        
        print("\n🎉 Report generation completed!")
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()