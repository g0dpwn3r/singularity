import os
import base64
import json

class CompressFiles:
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
            self.compress()

    def scan_folder(self):
        for root, dirs, files in os.walk(self.input_path):
            for file in files:
                self.files.append(os.path.join(root, file))

    def compress_file(self, file_path):
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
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
            rel_path = os.path.relpath(file_path, self.input_path)
            comp_path = os.path.join(self.output_path, rel_path + '.comp')
            os.makedirs(os.path.dirname(comp_path), exist_ok=True)
            with open(comp_path, 'w') as f:
                f.write(compressed_str)
            index_path = comp_path + '.index'
            with open(index_path, 'w') as f:
                json.dump(index, f)
            if not self.keep_original:
                os.remove(file_path)
        except Exception as e:
            self.errors.append(f"Error compressing {file_path}: {e}")

    def compress(self):
        for file_path in self.files:
            self.compress_file(file_path)

    def __repr__(self):
        return repr(self.errors)
