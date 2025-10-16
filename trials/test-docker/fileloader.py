import os
import subprocess

# 'apache', 'git' and 'zsh' -> pacman
packages = [
    'apache',
    'git',
    'zsh'
]

# get the list of files
def get_files_list(package):
    with open(f"./fileslist/output_{package}.txt") as f:
        files = f.readlines()
    return files

# create the package's folder
def create_package(package):
    os.makedirs(f"./files/{package}", exist_ok=True)

# copy the files into a folder
def copy_listed_files(package, file_list):
    for file_name in file_list:
        file_name = file_name.strip()
        
        subprocess.run("docker exec -it 3fe")

        command = ["docker", "cp", f"3fe:{file_name}", "."]
        print(command)
        subprocess.run(command, cwd=f"./files/{package}")

# do analysis on the files
def analysis_files():
    pass

for i in packages:
    files_list = get_files_list(i)
    create_package(i)
    copy_listed_files(i, files_list)

