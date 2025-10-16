import pytest
from unittest.mock import patch, MagicMock
from binscan.definitions.class_binproj import BinProj
from binscan.main import create_database
from binscan.config import BinScanConfig
from binscan.docker_handler.docker_handler import DockerHandler
from binscan.definitions.class_proj import Proj
from binscan.sql_handler.sql_handler import SQLHandler
import shutil
import os
import sqlite3

@patch('binscan.main.DockerHandler')
@patch('binscan.main.BinScanConfig')
def test_create_database(mock_BinScanConfig, mock_DockerHandler):
    mock_docker = mock_DockerHandler.return_value
    mock_docker.install_project.return_value = "Successful"
    mock_docker.retrieve_binaries.return_value = "Successful retrieve binaries"
    def mock_retrieve_binary_list(proj: Proj):
        project_dict = {
            "git": [
                    "/usr/bin/git",
                    "/usr/bin/git-shell",
                    "/usr/bin/scalar",
                    "/usr/lib/git-core/git-credential-libsecret",
                    "/usr/lib/git-core/git-daemon",
                    "/usr/lib/git-core/git-http-backend",
                    "/usr/lib/git-core/git-http-fetch",
                    "/usr/lib/git-core/git-http-push",
                    "/usr/lib/git-core/git-imap-send",
                    "/usr/lib/git-core/git-remote-http",
                    "/usr/lib/git-core/git-sh-i18n--envsubst"
                ],
            "zsh": [
                    "/usr/bin/zsh",
                    "/usr/bin/zsh-5.9"
                ],
            "apache": [
                    "/usr/bin/ab",
                    "/usr/bin/checkgid",
                    "/usr/bin/fcgistarter",
                    "/usr/bin/htcacheclean",
                    "/usr/bin/htdbm",
                    "/usr/bin/htdigest",
                    "/usr/bin/htpasswd",
                    "/usr/bin/httpd",
                    "/usr/bin/httxt2dbm",
                    "/usr/bin/logresolve",
                    "/usr/bin/rotatelogs",
                    "/usr/bin/suexec"
                ]
            }
        return project_dict[proj.project_name]
    def unzip_rm_files(x, y):
        return f"Successful output {x, y}"
    mock_docker.retrieve_binary_list.side_effect = mock_retrieve_binary_list
    mock_docker.unzip_rm_files.side_effect = unzip_rm_files

    mock_bsconfig = mock_BinScanConfig.return_value
    mock_bsconfig.file_output_dir = "./tests/files/"
    def get_file_output_dir():
        return "./tests/files/"
    mock_bsconfig.get_file_output_dir.side_effect = get_file_output_dir

    shutil.copytree("./tests/data/docker_binaries/", "./tests/files/", dirs_exist_ok=True)

    project_list = [
            ["git", "extra"],
            ["zsh","extra"],
            ["apache", "extra"]
        ]
    create_database(project_list, step=1)