import os
import sys

class BinScanConfig():
    def __init__(self):
        self.output_dir = "./fileslist/"
        self.file_output_dir = "./files/"
        self.completion_cache_file = "./binscan/project_handler/completion.cache"
        self.pacman_cache = "./binscan/project_handler/pacman"

    def get_output_dir(self):
        return self.output_dir
    
    def debug(self, e_text):
        print(e_text)

    def set_output_dir(self, new_dir):
        self.output_dir = new_dir

    def get_file_output_dir(self):
        return self.file_output_dir

    def set_file_output_dir(self, new_dir):
        self.file_output_dir = new_dir