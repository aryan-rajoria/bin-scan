import sqlite3
from time import sleep
from binscan.sql_handler.sql_schema import create_schema
import os

def flush_to_external_disk(self, db_file_path):
    """
    Flushes the in-memory database data to a disk-based SQLite file by merging
    new data from multiple SQL files (each having their own auto-incremented IDs).
    This function reassigns new primary keys for the main tables and updates the
    linking tables with the correct foreign keys to preserve relationships.
    
    :param db_file_path: Path to the SQLite database file.
    """
    # Attach the target (disk) database
    self.cursor.execute(f"ATTACH DATABASE '{db_file_path}' AS disk_db;")
    pid = os.getpid()
    
    self.config.debug(f"completed attaching {pid}")
    # Create tables in the disk database with the proper schema.
    create_schema(self.cursor, prefix="disk_db.")
    self.conn.commit()
    
    # Mapping dictionaries to remap old (in-memory) IDs to new (disk) IDs.
    project_mapping = {}
    binary_mapping = {}
    system_call_mapping = {}
    symbol_mapping = {}
    protection_mapping = {}
    
    # Process the main tables one by one.
    # --- Insert Projects ---
    self.cursor.execute("SELECT project_id, project_name, project_version, project_purl FROM Project;")
    for old_project_id, project_name, project_version, project_purl in self.cursor.fetchall():
        self.cursor.execute(
            "INSERT INTO disk_db.Project (project_name, project_version, project_purl) VALUES (?, ?, ?);",
            (project_name, project_version, project_purl)
        )
        new_project_id = self.cursor.lastrowid
        project_mapping[old_project_id] = new_project_id
    self.conn.commit()
    
    # --- Insert Binaries ---
    self.cursor.execute("SELECT binary_id, project_id, binary_name FROM Binary;")
    for old_binary_id, old_project_id, binary_name in self.cursor.fetchall():
        new_project_id = project_mapping.get(old_project_id)
        self.cursor.execute(
            "INSERT INTO disk_db.Binary (project_id, binary_name) VALUES (?, ?);",
            (new_project_id, binary_name)
        )
        new_binary_id = self.cursor.lastrowid
        binary_mapping[old_binary_id] = new_binary_id
    self.conn.commit()
    
    # --- Insert System Calls ---
    self.cursor.execute("SELECT system_call_id, description FROM System_calls;")
    for old_sys_call_id, description in self.cursor.fetchall():
        self.cursor.execute(
            "INSERT INTO disk_db.System_calls (description) VALUES (?);",
            (description,)
        )
        new_sys_call_id = self.cursor.lastrowid
        system_call_mapping[old_sys_call_id] = new_sys_call_id
    self.conn.commit()
    
    # --- Insert Symbol Names (avoiding duplicates) ---
    # self.cursor.execute("SELECT symbol_id, symbol_name FROM Symbol_names;")
    # for old_symbol_id, symbol_name, function_data, function_hash, fuzzy_hash in self.cursor.fetchall():
    #     self.cursor.execute(
    #         "INSERT OR IGNORE INTO disk_db.Symbol_names (symbol_name) VALUES (?);",
    #         (symbol_name, function_data, function_hash, fuzzy_hash,)
    #     )
    #     # Fetch the new id (whether it was inserted now or already existed)
    #     self.cursor.execute(
    #         "SELECT symbol_id FROM disk_db.Symbol_names WHERE symbol_name = ?;",
    #         (symbol_name,)
    #     )
    #     new_symbol_id = self.cursor.fetchone()[0]
    #     symbol_mapping[old_symbol_id] = new_symbol_id
    # self.conn.commit()
    
        # --- Insert Symbol Names (avoiding duplicates) ---
    self.cursor.execute("SELECT symbol_id, symbol_name FROM Symbol_names;")
    for old_symbol_id, symbol_name in self.cursor.fetchall():
        self.cursor.execute(
            "INSERT OR IGNORE INTO disk_db.Symbol_names (symbol_name) VALUES (?);",
            (symbol_name,)
        )
        # Fetch the new id (whether it was inserted now or already existed)
        self.cursor.execute(
            "SELECT symbol_id FROM disk_db.Symbol_names WHERE symbol_name = ?;",
            (symbol_name,)
        )
        new_symbol_id = self.cursor.fetchone()[0]
        symbol_mapping[old_symbol_id] = new_symbol_id
    self.conn.commit()

    # --- Insert Protection Bits (avoiding duplicates) ---
    self.cursor.execute("SELECT protection_id, protection_name FROM Protection_bit;")
    for old_prot_id, protection_name in self.cursor.fetchall():
        self.cursor.execute(
            "INSERT OR IGNORE INTO disk_db.Protection_bit (protection_name) VALUES (?);",
            (protection_name,)
        )
        self.cursor.execute(
            "SELECT protection_id FROM disk_db.Protection_bit WHERE protection_name = ?;",
            (protection_name,)
        )
        new_prot_id = self.cursor.fetchone()[0]
        protection_mapping[old_prot_id] = new_prot_id
    self.conn.commit()
    
    # Now handle the link (junction) tables using the above mappings.
    # --- System_calls_link: remap binary_id and system_call_id ---
    self.cursor.execute("SELECT binary_id, system_call_id FROM System_calls_link;")
    for old_binary_id, old_sys_call_id in self.cursor.fetchall():
        new_binary_id = binary_mapping.get(old_binary_id)
        new_sys_call_id = system_call_mapping.get(old_sys_call_id)
        if new_binary_id is not None and new_sys_call_id is not None:
            self.cursor.execute(
                "INSERT INTO disk_db.System_calls_link (binary_id, system_call_id) VALUES (?, ?);",
                (new_binary_id, new_sys_call_id)
            )
    self.conn.commit()
    
    # --- Binary_symbols_link: remap binary_id and symbol_id ---
    self.cursor.execute("SELECT binary_id, symbol_id FROM Binary_symbols_link;")
    for old_binary_id, old_symbol_id in self.cursor.fetchall():
        new_binary_id = binary_mapping.get(old_binary_id)
        new_symbol_id = symbol_mapping.get(old_symbol_id)
        if new_binary_id is not None and new_symbol_id is not None:
            self.cursor.execute(
                "INSERT INTO disk_db.Binary_symbols_link (binary_id, symbol_id) VALUES (?, ?);",
                (new_binary_id, new_symbol_id)
            )
    self.conn.commit()
    
    # --- Binary_protection: remap binary_id and protection_id ---
    self.cursor.execute("SELECT binary_id, protection_id FROM Binary_protection;")
    for old_binary_id, old_prot_id in self.cursor.fetchall():
        new_binary_id = binary_mapping.get(old_binary_id)
        new_prot_id = protection_mapping.get(old_prot_id)
        if new_binary_id is not None and new_prot_id is not None:
            self.cursor.execute(
                "INSERT INTO disk_db.Binary_protection (binary_id, protection_id) VALUES (?, ?);",
                (new_binary_id, new_prot_id)
            )
    self.conn.commit()
    
    # After merging, clear the in-memory tables to prepare for new data.
    for table in ["Project", "Binary", "System_calls", "System_calls_link",
                  "Symbol_names", "Binary_symbols_link", "Protection_bit", "Binary_protection"]:
        self.cursor.execute(f"DELETE FROM {table};")
    self.conn.commit()
    
    # Detach the disk database
    self.cursor.execute("DETACH DATABASE disk_db;")
