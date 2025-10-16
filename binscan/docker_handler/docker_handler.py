import docker
import os
import subprocess

from binscan.config import BinScanConfig
from binscan.definitions.class_proj import Proj


class DockerHandler():
    
    def __init__(self, config: BinScanConfig, get_arch_docker=True):
        self.dc = docker.from_env()
        self.config = config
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
        else:
            self.renew_container()
        return None

    def run_command(self, command):
        self.config.debug(f"Running command: {command}")
        output = self.container.exec_run(command).output.decode()
        return output
    
    def install_project(self, proj: Proj):
        # install_cmd = f"yay -Syu --noconfirm {proj.project_repo.lower()}/{proj.project_name}"
        # update_cmd = f"sudo -u newuser {install_cmd}"
        update_cmd = f"pacman -Syu --noconfirm {proj.project_name}"
        output = self.run_command(update_cmd)
        self.config.debug(output)
        return output
    
    def _is_binary(self, f_path):
        check_command = f"file {f_path}"
        output = self.run_command(check_command)
        if "ELF" in output and ("executable" in output or "shared" in output):
            return True
        return False
    
    def retrieve_binary_list(self, proj: Proj):
        os.makedirs(proj.config.get_output_dir(), exist_ok=True)
        proj_name = proj.project_name
        output_path = proj.output_dir
        # yay_command = f"yay -Ql {proj_name}"
        # file_list_command = f"sudo -u newuser {yay_command}"
        file_list_command = f"pacman -Ql {proj_name}"
        file_name_list = []
        output = self.run_command(file_list_command).split("\n")
        for f_name in output:
            try:
                if f_name != '':
                    proj_name_returned, f_path = f_name.split()
                    if self._is_binary(f_path):
                        self.config.debug(f"This {f_path} is a binary")
                        file_name_list.append(f_path)
            except Exception as e:
                self.config.debug(f"f_name -> {f_name}")
                self.config.debug(f"error -> {e}")
                continue
            
        with open(output_path, 'w') as f:
            for file_name in file_name_list:
                f.write(file_name + "\n")
        
        proj.files_name_list = file_name_list
        return file_name_list
    
    def retrieve_binaries(self, file_name_list, proj: Proj):
        proj_name = proj.project_name
        project_dir = proj.binary_output_dir
        os.makedirs(project_dir, exist_ok=True)
        for file_name_iter in range(len(file_name_list)):
            file_name = file_name_list[file_name_iter]
            bits, stat = self.container.get_archive(file_name)
            file_output_path = os.path.join(project_dir,  f"{proj_name}_{file_name_iter}.tar")
            with open(file_output_path, 'wb') as f:
                for chunk in bits:
                    f.write(chunk)
            # print("completed:", file_output_path)
    
    def unzip_rm_files(self, proj: Proj, files_num):
        proj_name = proj.project_name
        project_dir = proj.binary_output_dir
        for i in range(files_num):
            arc_unzip_cmd_LO = f"tar -xvf ./{proj_name}_{i}.tar"
            output = subprocess.run(arc_unzip_cmd_LO, cwd=project_dir, shell=True, capture_output=True).stdout.decode()
            print(output)
            rm_zip_file_LO = f"rm ./{proj_name}_{i}.tar"
            output = subprocess.run(rm_zip_file_LO, cwd=project_dir, shell=True, capture_output=True).stdout.decode()
            print(output)
    
    def uninstall_project(self, proj: Proj):
        uninstall_cmd = f"yay -R --noconfirm {proj.project_name}"
        update_cmd = f"sudo -u newuser {uninstall_cmd}"
        output = self.run_command(update_cmd)
        return output

    def renew_container(self):
        if self.container:
            self.container.stop()
            self.container.remove()
        self.config.debug(f"Old container id {self.container}")
        self.container = self.dc.containers.run("binscan-arch", detach=True, tty=True)
        self.config.debug(f"New container id {self.container}")
    
    def new_container(self):
        """For multi threading scenarios"""
        self.config.debug(f"Old container id {self.container}")
        self.container = self.dc.containers.run("binscan-arch", detach=True, tty=True)
        self.config.debug(f"New container id {self.container}")
    
    def __del__(self):
        self.config.debug("Docker handler is being deleted")
        if self.container:
            self.container.stop()
            self.container.remove()
    


## Example for using the DockerHandler:
## Note: this functionality is now moved to the install_project_list function

# sc = ScannerConfig()
# do = DockerHandler(config=sc)

# project_list = [
#     "git",
#     "apache",
#     "zsh"
# ]

# for proj_name in project_list:
#     do.install_project(proj_name)
#     file_name_list = do.retrieve_binary_list(proj_name)
#     print(file_name_list)
#     do.retrieve_binaries(file_name_list, proj_name)
#     do.unzip_rm_files(proj_name, len(file_name_list))

