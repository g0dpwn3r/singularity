import lzma
import bz2
import zlib
import base64
from abc import ABC, abstractmethod
from typing import Callable, Optional, Any, Iterator, Tuple, List
from io import BytesIO
import threading
import time


class CompressionAlgorithm(ABC):
    """Abstract base class for compression algorithms."""

    def __init__(self, level: int = 6):
        """
        Initialize compression algorithm.

        Args:
            level: Compression level (1-9, where 1 is fastest, 9 is best compression)
        """
        if not 1 <= level <= 9:
            raise ValueError("Compression level must be between 1 and 9")
        self.level = level

    @abstractmethod
    def compress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """
        Compress data.

        Args:
            data: Data to compress
            progress_callback: Optional callback for progress updates (0.0 to 1.0)

        Returns:
            Compressed data
        """
        pass

    @abstractmethod
    def decompress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """
        Decompress data.

        Args:
            data: Data to decompress
            progress_callback: Optional callback for progress updates (0.0 to 1.0)

        Returns:
            Decompressed data
        """
        pass

    @abstractmethod
    def get_name(self) -> str:
        """Get algorithm name."""
        pass

    def compress_stream(self, input_stream: BytesIO, output_stream: BytesIO,
                       progress_callback: Optional[Callable[[float], None]] = None,
                       chunk_size: int = 8192) -> None:
        """
        Compress data from input stream to output stream.

        Args:
            input_stream: Input data stream
            output_stream: Output compressed stream
            progress_callback: Optional progress callback
            chunk_size: Size of chunks to process
        """
        total_size = input_stream.seek(0, 2)
        input_stream.seek(0)
        processed = 0

        while True:
            chunk = input_stream.read(chunk_size)
            if not chunk:
                break

            compressed_chunk = self.compress(chunk)
            output_stream.write(compressed_chunk)

            processed += len(chunk)
            if progress_callback and total_size > 0:
                progress_callback(processed / total_size)

    def decompress_stream(self, input_stream: BytesIO, output_stream: BytesIO,
                         progress_callback: Optional[Callable[[float], None]] = None,
                         chunk_size: int = 8192) -> None:
        """
        Decompress data from input stream to output stream.

        Args:
            input_stream: Input compressed stream
            output_stream: Output decompressed stream
            progress_callback: Optional progress callback
            chunk_size: Size of chunks to process
        """
        total_size = input_stream.seek(0, 2)
        input_stream.seek(0)
        processed = 0

        while True:
            chunk = input_stream.read(chunk_size)
            if not chunk:
                break

            decompressed_chunk = self.decompress(chunk)
            output_stream.write(decompressed_chunk)

            processed += len(chunk)
            if progress_callback and total_size > 0:
                progress_callback(processed / total_size)


class LZMACompression(CompressionAlgorithm):
    """LZMA compression algorithm implementation."""

    def get_name(self) -> str:
        return "LZMA"

    def compress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """Compress data using LZMA."""
        try:
            # Map level 1-9 to LZMA preset (0-9)
            preset = self.level - 1
            compressed = lzma.compress(data, preset=preset)
            if progress_callback:
                progress_callback(1.0)
            return compressed
        except Exception as e:
            raise RuntimeError(f"LZMA compression failed: {e}")

    def decompress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """Decompress LZMA data."""
        try:
            decompressed = lzma.decompress(data)
            if progress_callback:
                progress_callback(1.0)
            return decompressed
        except Exception as e:
            raise RuntimeError(f"LZMA decompression failed: {e}")


class BZIP2Compression(CompressionAlgorithm):
    """BZIP2 compression algorithm implementation."""

    def get_name(self) -> str:
        return "BZIP2"

    def compress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """Compress data using BZIP2."""
        try:
            # Map level 1-9 to BZIP2 compresslevel (1-9)
            compressed = bz2.compress(data, compresslevel=self.level)
            if progress_callback:
                progress_callback(1.0)
            return compressed
        except Exception as e:
            raise RuntimeError(f"BZIP2 compression failed: {e}")

    def decompress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """Decompress BZIP2 data."""
        try:
            decompressed = bz2.decompress(data)
            if progress_callback:
                progress_callback(1.0)
            return decompressed
        except Exception as e:
            raise RuntimeError(f"BZIP2 decompression failed: {e}")


class DEFLATECompression(CompressionAlgorithm):
    """DEFLATE (zlib) compression algorithm implementation."""

    def get_name(self) -> str:
        return "DEFLATE"

    def compress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """Compress data using DEFLATE."""
        try:
            # Map level 1-9 to zlib level (0-9, where 0 is no compression)
            # Level 1 becomes zlib level 1, level 9 becomes zlib level 9
            compressed = zlib.compress(data, level=self.level)
            if progress_callback:
                progress_callback(1.0)
            return compressed
        except Exception as e:
            raise RuntimeError(f"DEFLATE compression failed: {e}")

    def decompress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """Decompress DEFLATE data."""
        try:
            decompressed = zlib.decompress(data)
            if progress_callback:
                progress_callback(1.0)
            return decompressed
        except Exception as e:
            raise RuntimeError(f"DEFLATE decompression failed: {e}")


class CustomCompression(CompressionAlgorithm):
    """Custom Base64 + deduplication compression algorithm."""

    def get_name(self) -> str:
        return "CUSTOM"

    def compress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """
        Compress data using custom algorithm.

        Returns:
            Compressed data as bytes (serialized tuple)
        """
        try:
            b64_str = base64.b64encode(data).decode('utf-8')
            compressed = []
            index = []
            i = 0

            total_len = len(b64_str)
            while i < total_len:
                if progress_callback and total_len > 0:
                    progress_callback(i / total_len)

                if i < total_len - 1 and b64_str[i] == b64_str[i+1]:
                    compressed.append(b64_str[i])
                    index.append(len(compressed) - 1)
                    i += 2
                else:
                    compressed.append(b64_str[i])
                    i += 1

            compressed_str = ''.join(compressed)
            if progress_callback:
                progress_callback(1.0)

            # Serialize the tuple as bytes for consistency with other algorithms
            import pickle
            return pickle.dumps((compressed_str, index))
        except Exception as e:
            raise RuntimeError(f"Custom compression failed: {e}")

    def decompress(self, data: bytes, progress_callback: Optional[Callable[[float], None]] = None) -> bytes:
        """
        Decompress data using custom algorithm.
        """
        try:
            import pickle
            compressed_str, index = pickle.loads(data)

            compressed = list(compressed_str)

            total_operations = len(index)
            for op_count, pos in enumerate(reversed(index)):
                if progress_callback and total_operations > 0:
                    progress_callback((total_operations - op_count) / total_operations)

                if pos < len(compressed):
                    car = compressed[pos]
                    compressed.insert(pos, car)

            b64_str = ''.join(compressed)
            if progress_callback:
                progress_callback(1.0)
            return base64.b64decode(b64_str)
        except Exception as e:
            raise RuntimeError(f"Custom decompression failed: {e}")


class CompressionManager:
    """Registry and factory for compression algorithms."""

    def __init__(self):
        self._algorithms = {}
        self._register_builtin_algorithms()

    def _register_builtin_algorithms(self):
        """Register built-in compression algorithms."""
        self.register_algorithm(LZMACompression)
        self.register_algorithm(BZIP2Compression)
        self.register_algorithm(DEFLATECompression)
        self.register_algorithm(CustomCompression)

    def register_algorithm(self, algorithm_class: type) -> None:
        """
        Register a compression algorithm class.

        Args:
            algorithm_class: Class that inherits from CompressionAlgorithm
        """
        if not issubclass(algorithm_class, CompressionAlgorithm):
            raise TypeError("Algorithm class must inherit from CompressionAlgorithm")

        instance = algorithm_class()
        name = instance.get_name()
        self._algorithms[name] = algorithm_class

    def get_algorithm(self, name: str, level: int = 6) -> CompressionAlgorithm:
        """
        Get a compression algorithm instance.

        Args:
            name: Algorithm name
            level: Compression level (1-9)

        Returns:
            CompressionAlgorithm instance
        """
        if name not in self._algorithms:
            available = list(self._algorithms.keys())
            raise ValueError(f"Unknown algorithm '{name}'. Available: {available}")

        return self._algorithms[name](level=level)

    def list_algorithms(self) -> list[str]:
        """List available algorithm names."""
        return list(self._algorithms.keys())

    def get_algorithm_info(self, name: str) -> dict:
        """
        Get information about an algorithm.

        Args:
            name: Algorithm name

        Returns:
            Dictionary with algorithm information
        """
        if name not in self._algorithms:
            raise ValueError(f"Unknown algorithm '{name}'")

        instance = self._algorithms[name]()
        return {
            'name': name,
            'description': getattr(instance, 'get_description', lambda: 'No description available')(),
            'supports_streaming': hasattr(instance, 'compress_stream'),
            'level_range': '1-9'
        }


# Global compression manager instance
compression_manager = CompressionManager()