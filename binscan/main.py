from binscan.config import BinScanConfig
from binscan.definitions.class_binproj import BinProj
from binscan.definitions.class_proj import Proj
from binscan.docker_handler.docker_handler import DockerHandler
from binscan.network_handler.proxy import rotate_proxy
from binscan.project_handler.project import get_projects_list
from binscan.sql_handler.sql_handler import SQLHandler
from time import sleep


def create_database(pl, step = 15, new_containers=False):
    """
    Creates the database for a give project list.
    The project list can be extremely long, the code divides 
    the list into computation chunks and handles each chunk
    It also has a merging feature
    """
    sc = BinScanConfig()
    projects_compiled = 0
    dh = DockerHandler(config=sc)
    if new_containers:
        dh.new_container()
    sh = SQLHandler(config=sc)
    pl_t = list(range(0, len(pl), step))
    pl_t.append(len(pl))
    sc.debug(pl_t)
    for i in range(len(pl_t)-1):
        projects_compiled += step
        try:
            sub_pl = pl[pl_t[i] : pl_t[i+1]]
            sub_plo = [Proj(project_name, project_repo, sc) for project_name, project_repo in sub_pl]
            bin_proj = BinProj(sub_plo, dh, sh, sc)
            install_output = bin_proj.install_project_list()

            if install_output != "Execution Successful":
                sc.debug(f"ERRORTAG: {install_output}")

            if install_output and "429" in install_output and "limit" in install_output:
            #     # Assume no break here
            #     rotate_proxy(config=sc)
            #     install_output = bin_proj.install_project_list()
                break

            if "error: failed to synchronize all databases" in install_output:
                dh.renew_container()
                sleep(600)
                sc.debug("Renewing Docker Container")
                bin_proj = BinProj(sub_plo, dh, sh, sc)
                install_output = bin_proj.install_project_list()
            bin_proj.extract_info()
            bin_proj.insert_to_database()
        except Exception as e:
            sc.debug(f"create_database ERRORTAG:\n{e}")
            dh.renew_container()
