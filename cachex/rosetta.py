'''
    Name:   rosetta.py
    Author: Keenan Stone
    Date:   7/19/23
    Desc:
        We want to support working interchangably with json and db files.
        This script can be used to easily translate existing filetypes into one another.
        Also intended to be used as a module, so as to read databases into dictionaries
        (`to_json`) and write dictionaries into database files (`to_database`).
        Connections are managed externally.
'''
import argparse
import json
import os
import sqlite3
from typing import Any, Dict


# ==============================================================================
def to_database(conn: sqlite3.Connection, data: Dict[str, Any]) -> None:
    create_table_if_not_exists(conn)
    insert_data_into_db(conn, data)

def to_json(conn: sqlite3.Connection) -> Dict[str, Any]:
    cursor = conn.cursor()
    cursor.execute('''SELECT key, value FROM data''')
    return {key: json.loads(value) if value.startswith('{') else value for key, value in cursor.fetchall()}
    
# ==============================================================================

def create_table_if_not_exists(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS data (key TEXT, value TEXT)''')
    conn.commit()

def insert_data_into_db(conn: sqlite3.Connection, data: Dict[str, Any]) -> None:
    cursor = conn.cursor()
    for key, value in data.items():
        if isinstance(value, dict):
            value = json.dumps(value)
        cursor.execute('''INSERT INTO data (key, value) VALUES (?, ?)''', (key, value))
    conn.commit()
    
def convert_file(source_file: str, destination_file: str) -> None:
    source_extension = os.path.splitext(source_file)[1]
    destination_extension = os.path.splitext(destination_file)[1]

    if source_extension == ".json" and destination_extension == ".db":
        # Convert from JSON to SQLite database
        with open(source_file, 'r') as json_file:
            data = json.load(json_file)

        conn = sqlite3.connect(destination_file)
        to_database(conn, data)
        conn.close()
        print("JSON data converted to SQLite database.")
    
    elif source_extension == ".db" and destination_extension == ".json":
        # Convert from SQLite database to JSON
        if not os.path.exists(source_file):
            print(f"Error: The file '{source_file}' does not exist or is not a valid SQLite database.")
            return

        conn = sqlite3.connect(source_file)
        data = to_json(conn)
        conn.close()

        with open(destination_file, 'w') as json_file:
            json.dump(data, json_file, indent=4)
        print("SQLite database data converted to JSON.")
    
    else:
        print("Unsupported conversion. Please provide either .json to .db or .db to .json conversion.")

if __name__ == "__main__":
    # Create an argument parser
    parser = argparse.ArgumentParser(description="Convert between .db and .json files")

    # Add arguments for source and destination file paths
    parser.add_argument("source", help="Source file path")
    parser.add_argument("destination", help="Destination file path")

    # Parse the command-line arguments
    args = parser.parse_args()

    # Call the conversion function with the provided arguments
    convert_file(args.source, args.destination)
