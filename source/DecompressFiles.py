import os
import base64
import json

class DecompressFiles:
    def __init__(self, input_path, output_path, keep_original=True):
        self.input_path = input_path
        self.output_path = output_path
        self.keep_original = keep_original
        self.files = []
        self.errors = []
        if not input_path:
            self.errors.append("You didn't provide a valid input path.")
        elif not output_path:
            self.errors.append("You haven't provided a valid output path.")
        else:
            self.scan_folder()
            self.decompress()

    def scan_folder(self):
        for root, dirs, files in os.walk(self.input_path):
            for file in files:
                if file.endswith('.comp'):
                    self.files.append(os.path.join(root, file))

    def decompress_file(self, file_path):
        try:
            index_path = file_path + '.index'
            with open(index_path, 'r') as f:
                index = json.load(f)
            with open(file_path, 'r') as f:
                compressed_str = f.read()
            compressed = list(compressed_str)
            for pos in reversed(index):
                if pos < len(compressed):
                    char = compressed[pos]
                    compressed.insert(pos, char)
            b64_str = ''.join(compressed)
            data = base64.b64decode(b64_str)
            rel_path = os.path.relpath(file_path, self.input_path)
            orig_path = os.path.join(self.output_path, rel_path[:-5])  # remove .comp
            os.makedirs(os.path.dirname(orig_path), exist_ok=True)
            with open(orig_path, 'wb') as f:
                f.write(data)
            if not self.keep_original:
                os.remove(file_path)
                os.remove(index_path)
        except Exception as e:
            self.errors.append(f"Error decompressing {file_path}: {e}")

    def decompress(self):
        for file_path in self.files:
            self.decompress_file(file_path)

    def __repr__(self):
        return repr(self.errors)
