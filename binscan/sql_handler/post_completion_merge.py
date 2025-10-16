import sqlite3
import os
from binscan.sql_handler.disk_flush import flush_to_external_disk
from binscan.config import BinScanConfig

class PostCompletionMerge():
    """
    Unlike initial approach we are merging on a single process because writing by itself can only
    by done by a single writer on sqlite3 (because of the locking mechanism)
    """
    def __init__(self, db_filename):
        self.db_filename = db_filename
        self.conn = sqlite3.connect(self.db_filename)
        self.cursor = self.conn.cursor()
        self.config = BinScanConfig()
    
    flush_to_disk = flush_to_external_disk

    def merge(self):
        self.flush_to_disk('database.db')


if __name__ == "__main__":
    
    # find the number of files in databases folder
    files = os.listdir('databases')
    for f in files:
        p = os.path.join('databases', f)
        print(p)
        if os.path.exists(p):
            print('exists')
            pcm = PostCompletionMerge(p)
            pcm.merge()
    
    print("complete merging")
    


