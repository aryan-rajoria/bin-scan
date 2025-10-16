import os
import sys

class ScannerConfig():
    def __init__(self):
        self.output_dir = "./fileslist/"
        self.file_output_dir = "./files"

    # Getter for output_dir
    def get_output_dir(self):
        return self.output_dir

    # Setter for output_dir
    def set_output_dir(self, new_dir):
        self.output_dir = new_dir

    # Getter for file_output_dir
    def get_file_output_dir(self):
        return self.file_output_dir

    # Setter for file_output_dir
    def set_file_output_dir(self, new_dir):
        self.file_output_dir = new_dir