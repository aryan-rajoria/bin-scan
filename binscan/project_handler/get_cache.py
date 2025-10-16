import os
import tarfile
from io import BytesIO

def retrieve_completion_cache(container):

    bits, stat = container.get_archive("/var/cache/yay/completion.cache")

    target_dir = os.path.dirname(os.path.abspath(__file__))
    
    file_bytes = b"".join(bits)
    file_like_object = BytesIO(file_bytes)
    with tarfile.open(fileobj=file_like_object) as tar:
        tar.extractall(path=target_dir)
    
    print(f"completion.cache has been updated successfully.")