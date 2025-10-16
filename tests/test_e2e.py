import pytest
from unittest.mock import patch, MagicMock, mock_open
from binscan.docker_handler.docker_handler import DockerHandler
from binscan.config import BinScanConfig

class MockScannerConfig:
    def get_output_dir(self):
        return '/mock/output/dir'

    def get_file_output_dir(self):
        return '/mock/file/output/dir'


def test_create_database_e2e():
    pass


def test_dockerhandler_e2e():
    # Mock Docker client and container
    # mock_docker_client = MagicMock()
    # mock_container = MagicMock()
    # mock_docker_client.containers.list.return_value = [mock_container]
    # mock_docker_from_env.return_value = mock_docker_client

    # # Mock container methods
    # mock_container.exec_run.return_value.output = b'project /usr/bin/mock_binary\n'
    # mock_container.get_archive.return_value = (iter([b'binary data']), None)

    # Initialize DockerHandler
    config = BinScanConfig()
    handler = DockerHandler(config)

    # Define the project list
    project_list = ["git", "apache", "zsh"]

    for proj_name in project_list:
        # Install project
        install_output = handler.install_project(proj_name)
        assert len(install_output) > 0

        # Retrieve binary list
        file_name_list = handler.retrieve_binary_list(proj_name)
        assert len(file_name_list) > 0

        # Retrieve binaries
        handler.retrieve_binaries(file_name_list, proj_name)

        # Unzip and remove files
        handler.unzip_rm_files(proj_name, len(file_name_list))
