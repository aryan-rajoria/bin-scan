def clone(self, db_file_path, retries, sqlite3, pid):
    for attempt in range(retries):
        try:
            self.config.debug(f"attempting: ATTACH DATABASE {pid}")
            # Attempt to attach the disk database
            self.cursor.execute(f"ATTACH DATABASE '{db_file_path}' AS disk_db;")

            # Set busy timeout for SQLite to wait when the db is locked
            self.cursor.execute("PRAGMA disk_db.busy_timeout = 10000;")  # 10 seconds

            # Set exclusive locking mode
            self.cursor.execute("PRAGMA disk_db.locking_mode = EXCLUSIVE;")
            self.cursor.execute("BEGIN EXCLUSIVE;")

            attached = True
            break
        except Exception as e:
            self.config.debug(f"There was an error {pid}:\n {e}")
            if 'locked' in str(e):
                try:
                    self.cursor.execute("DETACH DATABASE disk_db;")
                except sqlite3.OperationalError:
                    pass
                self.config.debug("locked state now sleeping for retry")
                
            else:
                raise e  # Raise any other unexpected errors