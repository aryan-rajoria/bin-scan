from typing import List
import os
from binscan.config import BinScanConfig
from binscan.definitions.class_proj import Proj
from binscan.docker_handler.docker_handler import DockerHandler
import sqlite3
from binscan.extraction_handler.symbols import symbol_information
from binscan.sql_handler.sql_handler import SQLHandler
import os

class BinProj():
    
    def __init__(self, proj_list: List[Proj], docker_handler: DockerHandler, sql_handler: SQLHandler, config: BinScanConfig):
        self.proj_list = proj_list
        self.docker_handler = docker_handler
        self.sql_handler = sql_handler
        self.config = config
        self.proj_symbols = {}

    def install_project_list(self):
        for proj_obj in self.proj_list:
            install_output = self.docker_handler.install_project(proj_obj)
            if "429" in install_output and "limit" in install_output:
                with open("projects_list.txt", "a") as f:
                    f.write(f"{proj_obj.project_name}\n")
                return install_output
            file_name_list = self.docker_handler.retrieve_binary_list(proj_obj)
            self.docker_handler.retrieve_binaries(file_name_list, proj_obj)
            self.docker_handler.unzip_rm_files(proj_obj, len(file_name_list))
        return "Execution Successful"

    
    def extract_info(self):
        for proj_obj in self.proj_list:
            self.proj_symbols[proj_obj.project_name] = {}
            proj_execs = os.listdir(proj_obj.binary_output_dir)
            for p_exec in proj_execs:
                exec_path = os.path.join(proj_obj.binary_output_dir, p_exec)
                symbols = symbol_information(exec_path)
                self.proj_symbols[proj_obj.project_name][exec_path] = symbols

    def insert_to_database(self):
        project_id = None
        for proj in self.proj_list:
            binary_rows = []
            symbol_rows = []
            project_rows = [proj.project_name, proj.project_version, proj.project_purl]
            self.sql_handler.insert_row("Project", ["project_name", "project_version", "project_purl"], project_rows)
            project_id = self.sql_handler.query_table_pk('Project', 'project_id', 'project_name', proj.project_name)
            
            #we add the symbols first, then use the symbols_id later
            symbol = [item for bin_name in self.proj_symbols[proj.project_name] for item in self.proj_symbols[proj.project_name][bin_name]]
            # symbol_rows.append((symbol,))
            self.sql_handler.add_symbols(symbol)

            # Insert all binaries to get the binary_id
            for bin_name in self.proj_symbols[proj.project_name].keys():
                binary_rows.append((project_id, bin_name,))
            self.sql_handler.batch_insert_rows("Binary", ["project_id", "binary_name"], binary_rows)

            for bin_name in self.proj_symbols[proj.project_name].keys():
                bin_symbol = self.proj_symbols[proj.project_name][bin_name]
                binary_id = self.sql_handler.query_table_pk('Binary', 'binary_id', 'binary_name', bin_name)
                bin_symbol_id = self.sql_handler.get_symbol_ids(bin_symbol)
                binary_id = [binary_id] * len(bin_symbol)
                symbol_rows.extend(list(zip(binary_id, bin_symbol_id)))
                
            self.sql_handler.batch_insert_rows("Binary_symbols_link", ['binary_id', 'symbol_id'], symbol_rows)

    def upload_to_database(self):
        pid = os.getpid()
        self.sql_handler.flush_to_disk(f'databases/database{pid}.db')
    
    def __del__(self):
        self.config.debug("Deleting BinProj, flushing to disk")
        self.upload_to_database()

        for proj in self.proj_list:
            self.docker_handler.uninstall_project(proj)
