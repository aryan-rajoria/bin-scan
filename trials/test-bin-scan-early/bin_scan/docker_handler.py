import docker
import os
import subprocess

from config import ScannerConfig


class DockerHandler():
    
    def __init__(self, config: ScannerConfig, get_arch_docker=True):
        self.dc = docker.from_env()
        self.config = config
        self.output_dir = self.config.get_output_dir()
        self.file_output_dir = self.config.get_file_output_dir()
        docker_list = self.dc.containers.list()
        docker_id = None
        for dl in docker_list:
            image_name = str(dl.image)
            if 'arch' in image_name:
                docker_id = dl.id
                continue
        self.container = None
        if docker_id:
            self.container = self.dc.containers.get(docker_id)
        return None

    def run_command(self, command):
        output = self.container.exec_run(command).output.decode()
        return output
    
    def install_project(self, proj_name):
        install_cmd = f"pacman -Syu --noconfirm {proj_name}"
        output = self.run_command(install_cmd)
        return output
    
    def _is_binary(self, f_path):
        check_command = f"file {f_path}"
        output = self.run_command(check_command)
        if "ELF" in output and "executable" in output:
            return True
        return False
    
    def retrieve_binary_list(self, proj_name):
        os.makedirs(self.output_dir, exist_ok=True)
        output_path = os.path.join(self.output_dir, f"output_{proj_name}.txt")
        file_list_command = f"pacman -Ql {proj_name}"
        file_name_list = []
        output = self.run_command(file_list_command).split("\n")
        for f_name in output:
            try:
                proj_name_returned, f_path = f_name.split()
            except:
                print("f_name ->", f_name)
                continue
            if self._is_binary(f_path):
                file_name_list.append(f_path)
        with open(output_path, 'w') as f:
            for file_name in file_name_list:
                f.write(file_name + "\n")
        return file_name_list
    
    def retrieve_binaries(self, file_name_list, proj_name):
        project_dir = os.path.join(self.file_output_dir, proj_name)
        os.makedirs(project_dir, exist_ok=True)
        for file_name_iter in range(len(file_name_list)):
            file_name = file_name_list[file_name_iter]
            bits, stat = self.container.get_archive(file_name)
            file_output_path = os.path.join(project_dir,  f"{proj_name}_{file_name_iter}.tar")
            with open(file_output_path, 'wb') as f:
                for chunk in bits:
                    f.write(chunk)
            # print("completed:", file_output_path)
    
    def unzip_rm_files(self, proj_name, files_num):
        project_dir = os.path.join(self.file_output_dir, proj_name)
        for i in range(files_num):
            arc_unzip_cmd_LO = f"tar -xvf ./{proj_name}_{i}.tar"
            output = subprocess.run(arc_unzip_cmd_LO, cwd=project_dir, shell=True, capture_output=True).stdout.decode()
            print(output)
            rm_zip_file_LO = f"rm ./{proj_name}_{i}.tar"
            output = subprocess.run(rm_zip_file_LO, cwd=project_dir, shell=True, capture_output=True).stdout.decode()
            print(output)


sc = ScannerConfig()
do = DockerHandler(config=sc)

project_list = [
    "git",
    "apache",
    "zsh"
]

for proj_name in project_list:
    do.install_project(proj_name)
    file_name_list = do.retrieve_binary_list(proj_name)
    print(file_name_list)
    do.retrieve_binaries(file_name_list, proj_name)
    do.unzip_rm_files(proj_name, len(file_name_list))

