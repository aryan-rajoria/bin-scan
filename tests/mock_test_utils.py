import os

class MockScannerConfig:
    def get_output_dir(self):
        return '/mock/output/dir'

    def get_file_output_dir(self):
        return '/mock/file/output/dir'