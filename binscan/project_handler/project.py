from binscan.config import BinScanConfig
import os
import re

def get_projects_list(config: BinScanConfig = BinScanConfig()):
    with open(config.completion_cache_file, 'r') as f:
        cache_list = f.readlines()
        project_list = []
        for proj in cache_list:
            project_name, project_repo = proj.strip().split('\t')
            if project_name.startswith('#'):
                continue
            project_list.append([project_name, project_repo])
    
    return project_list

def get_pacman_project_list(config: BinScanConfig = BinScanConfig()):
    project_list = []
    core_folder = os.path.join(config.pacman_cache, "core")
    extra_folder = os.path.join(config.pacman_cache, "extra")

    core_list = os.listdir(core_folder)
    core_list.extend(os.listdir(extra_folder))
    core_list = [i[:-1] for i in core_list]

    # pattern_2 = re.compile(r"([.]+)-([0-9\.]+)-([0-9]*)")
    pattern = re.compile(r"([a-z0-9\-\+\.\_]+)-([0-9\.\:]+)")
    # pattern = re.compile(r"([a-zA-Z0-9\-\+\._]+)-(r?\d+(?:\.\d+)*)?(?:[+_\-\.]?[a-f0-9]+)?(?:[+_\-\.]?\d+)?(?:[+_\-\.]?g?[a-f0-9]+)?(?:[+_\-\.]?[a-f0-9]+)?(?:[+_\-\.]?[0-9]+)?")

    for pkg in core_list:
        try:
            match = pattern.match(pkg)
            pkg_name, pkg_version = match.groups() #@IgnoreException
            project_list.append([pkg_name, 'pacman'])
        except:
            config.debug(f"ERROR IN Package: {pkg}")
    return project_list
