import pytest
from unittest.mock import patch, call
from docker.models.containers import Container
from binscan.docker_handler.docker_handler import DockerHandler
from binscan.config import BinScanConfig
from tests.mock_test_utils import MockScannerConfig

def test_initialization(mocker):
    # Mock the Docker client and its methods
    mock_docker_client = mocker.Mock()
    mock_container = mocker.Mock(spec=Container)
    mock_container.image = 'arch_image'
    mock_container.id = 'container_id'
    mock_docker_client.containers.list.return_value = [mock_container]
    mocker.patch('docker.from_env', return_value=mock_docker_client)

    # Initialize DockerHandler
    config = MockScannerConfig()
    handler = DockerHandler(config)

    # Assertions
    mock_docker_client.containers.list.assert_called_once()
    assert handler.container == mock_container

def test_run_command(mocker):
    # Mock the Docker container and its methods
    mock_container = mocker.Mock()
    mock_container.exec_run.return_value.output = b'command output'
    mocker.patch('docker.models.containers.Container', return_value=mock_container)

    # Initialize DockerHandler with the mocked container
    config = MockScannerConfig()
    handler = DockerHandler(config)
    handler.container = mock_container

    # Run command
    output = handler.run_command('ls')

    # Assertions
    mock_container.exec_run.assert_called_once_with('ls')
    assert output == 'command output'

def test_install_project(mocker):
    # Mock the Docker container and its methods
    mock_container = mocker.Mock()
    mock_container.exec_run.return_value.output = b'install output'
    mocker.patch('docker.models.containers.Container', return_value=mock_container)

    # Initialize DockerHandler with the mocked container
    config = MockScannerConfig()
    handler = DockerHandler(config)
    handler.container = mock_container

    # Install project
    output = handler.install_project('test_project')

    # Assertions
    mock_container.exec_run.assert_called_once_with('pacman -Syu --noconfirm test_project')
    assert output == 'install output'

def test_is_binary(mocker):
    # Mock the Docker container and its methods
    mock_container = mocker.Mock()
    mock_container.exec_run.return_value.output = b'/mock/path: ELF 64-bit LSB executable'
    mocker.patch('docker.models.containers.Container', return_value=mock_container)

    # Initialize DockerHandler with the mocked container
    config = MockScannerConfig()
    handler = DockerHandler(config)
    handler.container = mock_container

    # Check if file is binary
    result = handler._is_binary('/mock/path')

    # Assertions
    mock_container.exec_run.assert_called_once_with('file /mock/path')
    assert result is True

import os

def test_retrieve_binary_list(mocker):
    # Mock the Docker container and its methods
    mock_container = mocker.Mock()
    mock_container.exec_run.return_value.output = b'project /mock/path\n'
    mocker.patch('docker.models.containers.Container', return_value=mock_container)

    # Mock os.makedirs
    mocker.patch('os.makedirs')

    # Mock _is_binary method
    mocker.patch.object(DockerHandler, '_is_binary', return_value=True)

    # Initialize DockerHandler with the mocked container
    config = MockScannerConfig()
    handler = DockerHandler(config)
    handler.container = mock_container

    # Retrieve binary list
    result = handler.retrieve_binary_list('test_project')

    # Assertions
    os.makedirs.assert_called_once_with('/mock/output/dir', exist_ok=True)
    mock_container.exec_run.assert_called_once_with('pacman -Ql test_project')
    assert result == ['/mock/path']

def test_retrieve_binaries(mocker):
    # Mock the Docker container and its methods
    mock_container = mocker.Mock()
    mock_container.get_archive.return_value = (iter([b'binary data']), None)
    mocker.patch('docker.models.containers.Container', return_value=mock_container)

    # Mock os.makedirs
    mocker.patch('os.makedirs')

    # Mock open
    mock_open = mocker.mock_open()
    mocker.patch('builtins.open', mock_open)

    # Initialize DockerHandler with the mocked container
    config = MockScannerConfig()
    handler = DockerHandler(config)
    handler.container = mock_container

    # Retrieve binaries
    handler.retrieve_binaries(['/mock/path'], 'test_project')

    # Assertions
    os.makedirs.assert_called_once_with('/mock/file/output/dir/test_project', exist_ok=True)
    mock_container.get_archive.assert_called_once_with('/mock/path')
    mock_open.assert_called_once_with('/mock/file/output/dir/test_project/test_project_0.tar', 'wb')
    mock_open().write.assert_called_once_with(b'binary data')

@patch('subprocess.run')
def test_unzip_rm_files(mock_subprocess_run):
    # Initialize DockerHandler with the mocked configuration
    config = MockScannerConfig()
    handler = DockerHandler(config)

    # Define the project name and number of files
    proj_name = 'test_project'
    files_num = 3

    # Call the method under test
    handler.unzip_rm_files(proj_name, files_num)

    # Define the expected calls to subprocess.run
    expected_calls = []
    project_dir = f'/mock/file/output/dir/{proj_name}'
    for i in range(files_num):
        arc_unzip_cmd_LO = f"tar -xvf ./{proj_name}_{i}.tar"
        rm_zip_file_LO = f"rm ./{proj_name}_{i}.tar"
        expected_calls.append(call(arc_unzip_cmd_LO, cwd=project_dir, shell=True, capture_output=True))
        expected_calls.append(call(rm_zip_file_LO, cwd=project_dir, shell=True, capture_output=True))

    # Assert that subprocess.run was called with the expected commands
    mock_subprocess_run.assert_has_calls(expected_calls, any_order=False)

    # Assert that subprocess.run was called the expected number of times
    assert mock_subprocess_run.call_count == 2 * files_num