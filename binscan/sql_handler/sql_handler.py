import sqlite3
from typing import List

from binscan.config import BinScanConfig
from binscan.sql_handler.disk_flush import flush_to_external_disk
from binscan.sql_handler.sql_schema import create_schema

class SQLHandler:

    def __init__(self, config: BinScanConfig):
        # Create an in-memory SQLite database
        self.conn = sqlite3.connect(':memory:')
        self.cursor = self.conn.cursor()
        self.config = config
        self.config.debug("SQL Handler was initialized")
        self.initialize_db()
    
    def initialize_db(self):
        create_schema(self.cursor)
        self.conn.commit()
    
    def insert_row(self, table, columns, data):
        """
        Inserts a row into a given table.
        :param table: Name of the table.
        :param data: A dictionary mapping column names to values.
        """
        placeholders = ', '.join(['?'] * len(data))
        column_str = ", ".join(columns)
        sql = f"INSERT INTO {table} ({column_str}) VALUES ({placeholders})"
        self.cursor.execute(sql, data)
        self.conn.commit()
    
    def query_table_pk(self, table, column, selector, param):
        """
        Inserts a row into a given table.
        :param table: Name of the table.
        :param data: A dictionary mapping column names to values.
        """
        sql = f"SELECT {column} FROM {table} WHERE {selector} = '{param}'"
        self.cursor.execute(sql)
        output = self.cursor.fetchall()[0][0]
        return output
    
    def add_symbols(self, symbols: List[str]):
        sym = [(s,) for s in symbols]
        insert_query = "INSERT OR IGNORE INTO Symbol_names (symbol_name) VALUES (?)"
        self.cursor.executemany(insert_query, sym)

    def get_symbol_ids(self, symbols: List[str]):
        placeholders = ', '.join("?" * len(symbols))
        query = f"select symbol_name, symbol_id from Symbol_names where symbol_name in ({placeholders})"
        self.cursor.execute(query, symbols)
        output = self.cursor.fetchall()
        dict = {name: value for name, value in output}
        symbol_id = [dict[sym_iter] for sym_iter in symbols]
        # this condition is for debugging
        if symbol_id and type(symbol_id)== list:
            min = 5 if len(symbol_id)>5 else len(symbol_id)
            self.config.debug(symbol_id[:min])
        return symbol_id

    def batch_insert_rows(self, table, columns, data):
        """
        Batch insert a lot of data into the in memeory sql database.
        Dont forget to run the backup function periodically
        """
        if not data:
            return
        columns_str = ", ".join(columns)
        placeholders = ", ".join(['?'] * len(columns))
        sql = f"INSERT INTO {table} ({columns_str}) VALUES ({placeholders})"
        self.cursor.executemany(sql, tuple(data))
        self.conn.commit()
    
    def _copy_to_disk(self, file_path):
        """
        Copies the in-memory database to a disk file using the backup API.
        :param file_path: The file path to store the disk-based database.
        """
        disk_conn = sqlite3.connect(file_path)
        self.conn.backup(disk_conn)
        disk_conn.commit()
        disk_conn.close()
    
    flush_to_disk = flush_to_external_disk
    
    def close(self):
        """Closes the database connection."""
        self.conn.close()

####################################
##### Examples for SQL_handler #####
####################################

# Example usage
# if __name__ == "__main__":
#     sql_handler = SQLHandler()
    
#     # Insert an example row into the Project table
#     sql_handler.insert_row("Project", {
#         "project_name": "Test Project",
#         "project_version": "1.0",
#         "project_purl": "test://project"
#     })
    
#     # Optionally copy the in-memory database to a disk file
#     sql_handler.copy_to_disk("my_database.db")
    
#     # Close the database connection
#     sql_handler.close()
