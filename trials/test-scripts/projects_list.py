from binscan.project_handler.project import get_pacman_project_list
import json
import random
import docker
import re

_REMOVE_VER = re.compile(r'-\d+(?:\.\d+){1,2,3}$')

if __name__ == "__main__":
    dc = docker.from_env()
    docker_list = dc.containers.list()
    docker_id = None
    for dl in docker_list:
        image_name = str(dl.image)
        if 'arch' in image_name:
            docker_id = dl.id
            continue
    container = None
    if docker_id:
        container = dc.containers.get(docker_id)

    pl = get_pacman_project_list()
    pkg = {}
    

    # pll = random.sample(pl , 100)

    for package_name, repo in pl:
        package_name = package_name
        # print(package_name)
        pkg[package_name] = []

        package_name = _REMOVE_VER.sub('', package_name)
        pac_command = f"pacman -Si {package_name} | grep 'Depends On      :' | cut -c 19-"
        docker_command = ["sh", "-c", pac_command]
        output = container.exec_run(docker_command).output.decode()
        if "error: package" in output:
            continue
        x = output.split()
        pkg[package_name] = x
        # print(x)
    
    with open("trials/test-scripts/dependencygraph.json", "w") as f:
        json.dump(pkg, f)

    
