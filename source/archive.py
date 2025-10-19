import os
import json
import struct
import hashlib
import time
from typing import List, Dict, Any, Optional
import base64
from .compression import compression_manager, CompressionAlgorithm

# Existing compression algorithm (from CompressFiles.py)
def compress_data(data: bytes) -> tuple[str, List[int]]:
    """Compress data using the existing algorithm."""
    b64_str = base64.b64encode(data).decode('utf-8')
    compressed = []
    index = []
    i = 0
    while i < len(b64_str):
        if i < len(b64_str) - 1 and b64_str[i] == b64_str[i+1]:
            compressed.append(b64_str[i])
            index.append(len(compressed) - 1)
            i += 2
        else:
            compressed.append(b64_str[i])
            i += 1
    compressed_str = ''.join(compressed)
    return compressed_str, index

def decompress_data(compressed_str: str, index: List[int]) -> bytes:
    """Decompress data using the existing algorithm."""
    compressed = list(compressed_str)
    for pos in reversed(index):
        if pos < len(compressed):
            car = compressed[pos]
            compressed.insert(pos, car)
    b64_str = ''.join(compressed)
    return base64.b64decode(b64_str)

class ArchiveHeader:
    """256-byte header structure for .sz archives."""

    MAGIC = b'SZAR'  # 4 bytes
    VERSION = 1      # 4 bytes
    HEADER_SIZE = 256  # Total header size

    def __init__(self):
        self.magic = self.MAGIC
        self.version = self.VERSION
        self.flags = 0  # 4 bytes - extensible flags
        self.metadata_offset = 0  # 8 bytes - offset to metadata section
        self.data_offset = 0      # 8 bytes - offset to compressed data section
        self.metadata_size = 0    # 8 bytes - size of metadata
        self.data_size = 0        # 8 bytes - size of compressed data
        self.file_count = 0       # 4 bytes - number of files
        self.checksum = b''       # 32 bytes - SHA256 of header
        self.reserved = b'\x00' * (256 - 4 - 4 - 4 - 8 - 8 - 8 - 8 - 4 - 32)  # Padding to 256 bytes

    def pack(self) -> bytes:
        """Pack header into bytes."""
        # Calculate checksum first
        self.checksum = self.calculate_checksum()

        data = struct.pack('<4sLLLLQQQL32s',
                          self.magic,
                          self.version,
                          self.flags,
                          self.metadata_offset,
                          self.data_offset,
                          self.metadata_size,
                          self.data_size,
                          self.file_count,
                          0,  # reserved field
                          self.checksum)
        # Add remaining reserved bytes to reach HEADER_SIZE
        remaining = self.HEADER_SIZE - len(data)
        if remaining > 0:
            data += self.reserved[:remaining]
        return data.ljust(self.HEADER_SIZE, b'\x00')

    @classmethod
    def unpack(cls, data: bytes) -> 'ArchiveHeader':
        """Unpack header from bytes."""
        if len(data) < cls.HEADER_SIZE:
            raise ValueError("Header data too short")

        header = cls()
        (header.magic,
         header.version,
         header.flags,
         header.metadata_offset,
         header.data_offset,
         header.metadata_size,
         header.data_size,
         header.file_count,
         _,
         header.checksum) = struct.unpack('<4sLLLLQQQL32s', data[:80])

        if header.magic != cls.MAGIC:
            raise ValueError("Invalid archive format")

        return header

    def calculate_checksum(self) -> bytes:
        """Calculate SHA256 checksum of header data (excluding checksum field)."""
        # Create a copy of the data with zero checksum for calculation
        temp_data = struct.pack('<4sLLLLQQQL32s',
                               self.magic,
                               self.version,
                               self.flags,
                               self.metadata_offset,
                               self.data_offset,
                               self.metadata_size,
                               self.data_size,
                               self.file_count,
                               0,  # reserved
                               b'\x00' * 32)  # Zero checksum
        temp_data += self.reserved
        temp_data = temp_data.ljust(self.HEADER_SIZE, b'\x00')
        return hashlib.sha256(temp_data).digest()[:32]

    def validate_checksum(self) -> bool:
        """Validate header checksum."""
        return self.checksum == self.calculate_checksum()

class FileEntry:
    """Structure for individual file metadata."""

    def __init__(self, path: str, size: int, compressed_size: int,
                 checksum: str, mtime: float, permissions: int = 0o644,
                 compression_algorithm: str = "CUSTOM", compression_level: int = 6):
        self.path = path
        self.size = size
        self.compressed_size = compressed_size
        self.checksum = checksum  # SHA256 hex string
        self.mtime = mtime
        self.permissions = permissions
        self.compression_algorithm = compression_algorithm
        self.compression_level = compression_level
        self.index = []  # Compression index (for legacy/custom algorithm)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            'path': self.path,
            'size': self.size,
            'compressed_size': self.compressed_size,
            'checksum': self.checksum,
            'mtime': self.mtime,
            'permissions': self.permissions,
            'compression_algorithm': self.compression_algorithm,
            'compression_level': self.compression_level,
            'index': self.index
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FileEntry':
        """Create from dictionary."""
        entry = cls(
            data['path'],
            data['size'],
            data['compressed_size'],
            data['checksum'],
            data['mtime'],
            data.get('permissions', 0o644),
            data.get('compression_algorithm', 'CUSTOM'),
            data.get('compression_level', 6)
        )
        entry.index = data.get('index', [])
        return entry

class ArchiveWriter:
    """Class for creating .sz archives."""

    def __init__(self, output_path: str, compression_algorithm: str = "CUSTOM", compression_level: int = 6):
        self.output_path = output_path
        self.files: List[FileEntry] = []
        self.header = ArchiveHeader()
        self.compression_algorithm = compression_algorithm
        self.compression_level = compression_level
        self.compressor = compression_manager.get_algorithm(compression_algorithm, compression_level)

    def add_file(self, file_path: str, archive_path: Optional[str] = None) -> None:
        """Add a file to the archive."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        if archive_path is None:
            archive_path = os.path.basename(file_path)

        # Read file data
        with open(file_path, 'rb') as f:
            data = f.read()

        # Compress data using the selected algorithm
        compressed_data = self.compressor.compress(data)

        # Create file entry
        entry = FileEntry(
            path=archive_path,
            size=len(data),
            compressed_size=len(compressed_data),
            checksum=hashlib.sha256(data).hexdigest(),
            mtime=os.path.getmtime(file_path),
            permissions=os.stat(file_path).st_mode,
            compression_algorithm=self.compression_algorithm,
            compression_level=self.compression_level
        )

        # For custom algorithm, store the compressed data differently
        if self.compression_algorithm == "CUSTOM":
            import pickle
            compressed_str, index = pickle.loads(compressed_data)
            entry.index = index
            entry.compressed_size = len(compressed_str)

        self.files.append(entry)

    def add_directory(self, dir_path: str, base_path: str = "") -> None:
        """Add all files in a directory recursively."""
        for root, dirs, files in os.walk(dir_path):
            for file in files:
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, dir_path)
                if base_path:
                    archive_path = os.path.join(base_path, rel_path)
                else:
                    archive_path = rel_path
                self.add_file(full_path, archive_path)

    def write_archive(self) -> None:
        """Write the archive to disk."""
        # Prepare metadata
        metadata = {
            'files': [entry.to_dict() for entry in self.files],
            'created': time.time(),
            'version': '1.0',
            'compression_algorithm': self.compression_algorithm,
            'compression_level': self.compression_level
        }
        metadata_json = json.dumps(metadata, indent=2)
        metadata_bytes = metadata_json.encode('utf-8')

        # Prepare compressed data - for now, store as placeholder
        # In a full implementation, this would store the actual compressed file data
        compressed_data = b'PLACEHOLDER_COMPRESSED_DATA'

        # Update header
        self.header.file_count = len(self.files)
        self.header.metadata_offset = self.header.HEADER_SIZE
        self.header.metadata_size = len(metadata_bytes)
        self.header.data_offset = self.header.metadata_offset + self.header.metadata_size
        self.header.data_size = len(compressed_data)
        self.header.checksum = self.header.calculate_checksum()

        # Write archive
        with open(self.output_path, 'wb') as f:
            f.write(self.header.pack())
            f.write(metadata_bytes)
            f.write(compressed_data)

class ArchiveReader:
    """Class for reading and extracting .sz archives."""

    def __init__(self, archive_path: str):
        self.archive_path = archive_path
        self.header: Optional[ArchiveHeader] = None
        self.metadata: Optional[Dict[str, Any]] = None
        self.files: List[FileEntry] = []

    def open_archive(self) -> None:
        """Open and validate archive."""
        with open(self.archive_path, 'rb') as f:
            # Read header
            header_data = f.read(ArchiveHeader.HEADER_SIZE)
            self.header = ArchiveHeader.unpack(header_data)

            if not self.header.validate_checksum():
                raise ValueError("Archive header checksum mismatch")

            # Read metadata
            f.seek(self.header.metadata_offset)
            metadata_bytes = f.read(self.header.metadata_size)
            self.metadata = json.loads(metadata_bytes.decode('utf-8'))

            # Load file entries
            if self.metadata:
                self.files = [FileEntry.from_dict(entry) for entry in self.metadata['files']]

    def list_files(self) -> List[str]:
        """List all files in the archive."""
        return [entry.path for entry in self.files]

    def extract_file(self, file_path: str, output_path: str) -> None:
        """Extract a specific file."""
        entry = next((e for e in self.files if e.path == file_path), None)
        if not entry:
            raise FileNotFoundError(f"File not found in archive: {file_path}")

        # Get the appropriate decompressor for this file
        decompressor = compression_manager.get_algorithm(
            entry.compression_algorithm,
            entry.compression_level
        )

        # For now, this is a placeholder - real implementation would read compressed data
        # from the archive and decompress it
        # For custom algorithm, we'd use the stored index
        if entry.compression_algorithm == "CUSTOM":
            # Reconstruct compressed data from stored string and index
            compressed_str = "PLACEHOLDER"  # Would read from archive
            compressed_data = (compressed_str, entry.index)
            import pickle
            compressed_bytes = pickle.dumps(compressed_data)
            decompressed_data = decompressor.decompress(compressed_bytes)
        else:
            # For other algorithms, read compressed bytes directly
            compressed_bytes = b"PLACEHOLDER"  # Would read from archive
            decompressed_data = decompressor.decompress(compressed_bytes)

        # Write decompressed data to output file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'wb') as f:
            f.write(decompressed_data)

        # Restore file metadata
        os.utime(output_path, (entry.mtime, entry.mtime))
        os.chmod(output_path, entry.permissions)

    def extract_all(self, output_dir: str) -> None:
        """Extract all files to a directory."""
        for entry in self.files:
            output_path = os.path.join(output_dir, entry.path)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            self.extract_file(entry.path, output_path)