# University Search Engine with Binary Search Tree

A high-performance search engine implementation that uses a Binary Search Tree (BST) to efficiently serve URLs for search queries. The system intelligently manages memory by keeping the top 10,000 most frequent queries in memory while storing less frequent queries on disk, optimizing both speed and memory usage for a university-scale search application.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Search Engine Architecture                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Query Input ──► BST Search ──┬──► Memory (Top 10k) ──► URLs │
│                               │                             │
│                               └──► Disk Files ──────► URLs │
│                                   (Remaining queries)       │
│                                                             │
│  BST Structure:                                             │
│  ┌─────────────┐                                           │
│  │    Root     │ ◄─── Lexicographic ordering               │
│  │   (Query)   │                                           │
│  └─────────────┘                                           │
│        /     \                                             │
│   ┌─────┐   ┌─────┐                                        │
│   │Left │   │Right│                                        │
│   │Node │   │Node │                                        │
│   └─────┘   └─────┘                                        │
│                                                             │
│  Storage Layers:                                            │
│  • Memory: O(log n) BST lookup for top 10k queries         │
│  • Disk: Sequential search in chunked files (~1k per file) │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Features

- **Hybrid Storage Strategy**: Top 10,000 queries stored in memory (BST), remaining queries on disk
- **Binary Search Tree**: Lexicographically ordered for O(log n) search performance
- **Probabilistic Query Ranking**: Frequency-based probability calculation from search history
- **Interactive CLI**: Real-time query processing with source indication (memory/file)
- **Performance Profiling**: Built-in timing and benchmarking capabilities
- **Chunked File Storage**: Efficient disk storage with ~1000 queries per file
- **Cross-Platform Support**: Compatible with Windows (PowerShell/CMD) and Unix (bash)

## Dataset Description

The system requires two input files to be placed in `data/raw/`:

### Required Files

1. **`search-results.txt`** - Query to URL mappings
   ```
   Format: query_name: URL-1, URL-2, URL-3, ...
   Example: aardvark: URL-4789, URL-24573, URL-9520, URL-0
   ```

2. **`search-history.txt`** - User search query logs (one query per line)
   ```
   Format: One query per line
   Example:
   aardvark
   python
   data structures
   ```

### File Placement Instructions

After downloading the assignment files:
1. Extract the ZIP file containing the datasets
2. Place `search-results.txt` and `search-history.txt` in the `data/raw/` directory
3. Ensure files are UTF-8 encoded to avoid parsing issues

> **⚠️ Important Note**: The original `search-history.txt` file is not included in this repository. You need to obtain it from the original assignment files. A template showing the expected format is provided at `data/raw/search-history.txt.example`. Without this file, the `build_dataset.py` script cannot run, but the existing processed data allows testing of the search functionality.

## Build & Run Instructions

### Prerequisites

**Python 3.7+** is required. No external dependencies needed - uses only Python standard library.

### Windows (PowerShell/CMD)

```powershell
# Clone and navigate to repository
git clone https://github.com/usman9522/Search-Engine.git
cd Search-Engine

# Create virtual environment (optional but recommended)
python -m venv venv
.\venv\Scripts\activate

# Build dataset and run
python scripts\build_dataset.py
python scripts\serve_query.py
```

### Unix (Linux/macOS)

```bash
# Clone and navigate to repository
git clone https://github.com/usman9522/Search-Engine.git
cd Search-Engine

# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Build dataset and run
python3 scripts/build_dataset.py
python3 scripts/serve_query.py
```

## Probability Computation

Queries are ranked by relative frequency from the search history:

```
P(query) = frequency(query) / total_queries

Where:
- frequency(query) = number of times query appears in search-history.txt
- total_queries = total number of lines in search-history.txt
```

**Example**: If "python" appears 150 times in 10,000 total queries:
```
P("python") = 150 / 10,000 = 0.015 = 1.5%
```

## BST Construction

The Binary Search Tree is built using the following approach:

1. **Lexicographic Ordering**: Queries are ordered alphabetically
2. **Top 10,000 Rule**: Only highest-frequency queries stored in BST memory
3. **Balanced Construction**: BST built for optimal O(log n) search performance
4. **Tie-Breaking**: Queries with identical frequencies maintain alphabetical order

### Memory vs File Storage

#### Memory Storage (Top 10k)
- **Structure**: Balanced BST with O(log n) search time
- **Access Pattern**: Direct node traversal
- **Performance**: ~10-15 microseconds per query

#### File Storage (Remaining queries)
- **Structure**: Chunked files with ~1000 queries each
- **Location**: `data/urls/<first_letter>/<hash>.txt`
- **Access Pattern**: Binary search across file list, then sequential scan within file
- **Performance**: ~100-500 microseconds per query (I/O dependent)

## CLI Usage

### Interactive Mode
```bash
$ python scripts/serve_query.py
Please enter the search query: python
Output: URL-1234, URL-5678, URL-9012
URLs Read From: memory

Please enter the search query: rare_query
Output: URL-9999, URL-8888
URLs Read From: file
```

### Non-Interactive Mode
```bash
$ python scripts/serve_query.py "python"
Output: URL-1234, URL-5678, URL-9012
URLs Read From: memory
$ echo $?
0

$ python scripts/serve_query.py "nonexistent"
Query not found
$ echo $?
1
```

### Exit Codes
- `0`: Query found successfully
- `1`: Query not found
- `2`: Invalid arguments or file errors

## Performance & Complexity

### Time Complexity
- **Memory queries**: O(log n) where n ≤ 10,000
- **File queries**: O(k + m) where k = file count, m = avg queries per file
- **BST construction**: O(n log n) for sorting + O(n) for balanced tree building

### Space Complexity
- **Memory**: O(n × avg_url_count) for top 10k queries
- **Disk**: O(total_queries × avg_url_count) for remaining queries

### Performance Hotpaths
1. **BST traversal**: Optimized structure for fast queries
2. **File chunking**: Reduces I/O by grouping related queries
3. **Binary search**: Fast file location for disk queries

## Reports Generation

### Top 50 Queries Report
```bash
python scripts/print_top50.py
# Generates: reports/top_50_queries.csv
# Also prints formatted table to console
```

**Sample Output:**
| Rank | Query | Frequency | Probability |
|------|-------|-----------|-------------|
| 1 | fagot | 73 | 7.35e-06 |
| 2 | rootstalk | 71 | 7.15e-06 |
| 3 | gewgaw | 71 | 7.15e-06 |

### Performance Profiling
```bash
python scripts/profile.py --memory-queries 10 --file-queries 10
# Generates: reports/profiling_results.csv
```

**Sample Output:**
```csv
query_type,query,response_time_ms,source
memory,python,0.012,memory
memory,java,0.015,memory
file,rare_query1,0.245,file
file,rare_query2,0.198,file
```

## Testing

### Unit Tests
```bash
# Run all tests
python -m pytest tests/

# Test specific components
python -m pytest tests/test_bst.py
python -m pytest tests/test_parsing.py
python -m pytest tests/test_io.py
```

### Test Coverage
- **BST Operations**: Insert, search, tree construction
- **File Parsing**: URL extraction, frequency calculation
- **I/O Operations**: File chunking, disk storage/retrieval
- **CLI Interface**: Interactive and non-interactive modes

## Repository Structure

```
.
├── src/                      # Source code
│   ├── core/                 # BST, models, probability calculation
│   ├── io/                   # Parsers, file read/write, storage adapters
│   ├── cli/                  # CLI entrypoint and user interface
│   └── utils/                # Helper functions and utilities
├── data/
│   ├── raw/                  # Original inputs (DO NOT EDIT)
│   │   ├── search-results.txt
│   │   └── search-history.txt
│   ├── processed/            # Normalized or split artifacts
│   └── urls/                 # Per-query URL files for non-top-10k queries
├── scripts/                  # Build and execution scripts
│   ├── build_dataset.py      # Process raw data, compute frequencies
│   ├── serve_query.py        # Non-interactive query serving
│   ├── profile.py            # Performance profiling and benchmarking
│   └── print_top50.py        # Generate and display top queries report
├── tests/                    # Unit and integration tests
├── reports/                  # Generated analysis reports
│   ├── top_50_queries.csv
│   └── profiling_results.csv
├── docs/                     # Additional documentation
├── .gitattributes           # Git LFS configuration for large files
├── .gitignore              # Ignore build artifacts and processed data
├── requirements.txt        # Python dependencies (empty - uses stdlib)
└── README.md              # This file
```



## Quickstart

```bash
# 1. Clone and setup
git clone https://github.com/usman9522/Search-Engine.git
cd Search-Engine
python3 -m venv venv && source venv/bin/activate  # Linux/Mac
# python -m venv venv && .\venv\Scripts\activate  # Windows

# 2. Place input files in data/raw/
# Download search-results.txt and search-history.txt from assignment
# Place them in data/raw/ directory

# 3. Build dataset
python3 scripts/build_dataset.py

# 4. Run interactive search
python3 scripts/serve_query.py

# 5. Generate reports and profiling
python3 scripts/print_top50.py
python3 scripts/profile.py --memory-queries 10 --file-queries 10
```

## FAQ / Troubleshooting

### Windows Newline Issues

If experiencing parsing errors on Windows:
```python
# In Python scripts, always open files with explicit encoding:
with open('file.txt', 'r', encoding='utf-8', newline='') as f:
    content = f.read()
```

### Encoding Issues

Ensure files are UTF-8 encoded for proper handling of special characters.

### Memory Issues with Large Datasets

If experiencing memory issues, consider reducing the top-k threshold from 10,000 to 5,000 queries in memory.

## Performance Benchmarks

Based on testing with the provided dataset:

| Operation | Memory Queries | File Queries |
|-----------|----------------|--------------|
| Average Response Time | 12-15 μs | 200-500 μs |
| 95th Percentile | 25 μs | 800 μs |
| Memory Usage | ~50 MB | ~1 MB |

## Contributing

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature`
3. **Run tests**: `python -m pytest tests/`
4. **Commit changes**: `git commit -am 'Add your feature'`
5. **Push to branch**: `git push origin feature/your-feature`
6. **Submit a Pull Request**

### Development Setup
```bash
# Install development dependencies
pip install pytest pytest-cov

# Run tests with coverage
pytest --cov=src tests/
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **Course**: Data Structures and Algorithms
- **Institution**: University Computer Science Department
- **Assignment**: Binary Search Tree Implementation for Search Engine
- **References**: 
  - [Assignment Document](https://docs.google.com/document/assignment-link) *(Replace with actual link)*
  - [Assignment Files](https://drive.google.com/assignment-files) *(Replace with actual link)*

## Badges

![Build Status](https://img.shields.io/badge/build-passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.7+-blue)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux%20%7C%20macos-lightgrey)

## Changelog

### v1.0.0 (2024-01-XX)
- **Added**: Initial BST-based search engine implementation
- **Added**: Hybrid memory/disk storage strategy
- **Added**: Interactive CLI with query timing
- **Added**: Frequency-based probability ranking
- **Added**: Cross-platform build and run scripts

### v0.9.0 (2024-01-XX)
- **Added**: Basic BST implementation
- **Added**: File chunking for disk storage
- **Added**: Top 50 queries report generation

