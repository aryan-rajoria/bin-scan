from typing import List
import os
import subprocess

from binscan.definitions.class_bin import BinaryExec
from binscan.config import BinScanConfig

class Proj():
    
    def __init__(self, project_name, project_repo, config: BinScanConfig):
        self.project_name = project_name
        self.project_repo = project_repo
        self.project_version = 0
        self.project_purl = ''
        self.binary_files = []
        self.binary_obj: List[BinaryExec] = []
        self.files_name_list = None
        self.config = config
        self.output_dir = os.path.join(self.config.get_output_dir(), f"output_{project_name}.txt")
        self.binary_output_dir = os.path.join(self.config.get_file_output_dir(), project_name)
    
    def get_binary_files(self):
        return self.binary_files
    
    def get_attack_surface(self):
        total_attack_surface = []
        for i in self.binary_obj:
            total_attack_surface.extend(i.attack_surface)
    
    def get_files_list(self):
        return self.files_name_list

    def set_files_list(self, files_name_list):
        if type(files_name_list) == list:
            self.files_name_list = files_name_list
        else:
            print("Format of files_name_list is incorrect")
            raise TypeError("Format of files_name_list is incorrect, it should be list of binary file paths")

    def delete_files(self):
        """Safe deletion of all files in project"""
        print(f"Object {self.project_name} has begun garbage collection.")
        rm_file_cmd = f"rm -r {self.binary_output_dir}"
        output = subprocess.run(rm_file_cmd, shell=True,
                    capture_output=True).stdout.decode()
        print(output)
        print(f"Deleting {self.binary_output_dir} project.")
    
    def __del__(self):
        """Project Destruction"""
        self.config.debug(f"Project Deletion: {self.project_name}")
        self.delete_files()

        


