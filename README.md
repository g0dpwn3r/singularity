# Singularity Compression Algorithm

A custom file compression and decompression tool that uses Base64 encoding combined with character rearrangement and double character indexing for efficient file storage.

## Features

- **Base64 Encoding**: Converts binary data to text format
- **Character Rearrangement**: Optimizes storage by rearranging characters
- **Double Character Indexing**: Tracks positions of duplicate characters for compression
- **Recursive Folder Processing**: Handles entire directory structures
- **Error Handling**: Comprehensive error reporting
- **GUI Interface**: User-friendly graphical interface built with wxPython

## Installation

1. Ensure Python 3.x is installed
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Or manually:
   ```bash
   pip install wxpython
   ```

## Usage

### GUI Mode
Run the main application:
```bash
python main.pyw
```

### Command Line Usage

#### Compression
```python
from source.CompressFiles import CompressFiles

compressor = CompressFiles(input_path, output_path, keep_original=True)
```

#### Decompression
```python
from source.DecompressFiles import DecompressFiles

decompressor = DecompressFiles(input_path, output_path, keep_original=True)
```

## Algorithm Description

1. **Compression**:
   - Read binary file data
   - Encode to Base64 string
   - Identify consecutive duplicate characters
   - Remove one instance of each duplicate pair
   - Store positions of removed characters in an index file
   - Save compressed data and index

2. **Decompression**:
   - Read compressed data and index file
   - Reconstruct Base64 string by re-inserting duplicate characters
   - Decode from Base64 back to binary
   - Save original file

## File Structure

- `main.pyw`: Main GUI application entry point
- `source/CompressFiles.py`: Compression logic
- `source/DecompressFiles.py`: Decompression logic
- `GUI/`: Graphical user interface components
- `Inc/`: Compiled Python bytecode files

## License

See LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.