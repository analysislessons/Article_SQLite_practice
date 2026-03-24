import os
import csv
import sqlite3
import pandas as pd

# 1. Configuration and Schema Definitions
DB_NAME = "traffic_violations.db"
THIS_DIR = os.path.dirname(__file__) or "."
DB_PATH = os.path.join(THIS_DIR, DB_NAME)

DDL_DRIVERS = '''
CREATE TABLE IF NOT EXISTS drivers (
    PersonID INTEGER PRIMARY KEY,
    FirstName TEXT NOT NULL,
    LastName TEXT NOT NULL,
    RegistrationNumber TEXT NOT NULL
);
'''

DDL_TRAFFIC_VIOLATIONS = '''
CREATE TABLE IF NOT EXISTS traffic_violations (
    EventID INTEGER PRIMARY KEY,
    Date TEXT NOT NULL,
    PersonID INTEGER NOT NULL,
    OffenseID INTEGER NOT NULL
);
'''

DDL_VIOLATIONS_DETAILS = '''
CREATE TABLE IF NOT EXISTS violations_details (
    IdOffense INTEGER PRIMARY KEY,
    Offense TEXT NOT NULL,
    Points INTEGER NOT NULL,
    Amount INTEGER NOT NULL
);
'''

def load_csv_to_table(conn, filename, table_name, columns):
    """Read a comma-separated file and insert rows into the named table."""
    filepath = os.path.join(THIS_DIR, filename)
    cols_str = ", ".join(columns)
    placeholders = ",".join(["?" for _ in columns])
    insert_sql = f'INSERT OR IGNORE INTO {table_name} ({cols_str}) VALUES ({placeholders})'
    
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return

    rows = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=",")
        next(reader)  # Skip header row
        for r in reader:
            # Basic data cleaning and type conversion
            vals = [None if v == "" else v for v in r]
            for i, col in enumerate(columns):
                if col.lower() in ("personid", "eventid", "idoffense", "offenseid", "points", "amount"):
                    try:
                        vals[i] = int(vals[i]) if vals[i] is not None else None
                    except ValueError:
                        pass
            rows.append(tuple(vals))

    if rows:
        cur = conn.cursor()
        cur.executemany(insert_sql, rows)
        conn.commit()
        print(f"Loaded {len(rows)} rows into {table_name}.")

def interactive_console(conn):
    """Interactive SQL loop."""
    print("\n" + "="*40)
    print("INTERACTIVE SQL CONSOLE")
    print("Type your SQL query and press Enter.")
    print("Type 'exit' to quit.")
    print("="*40)
    
    cur = conn.cursor()
    while True:
        query_input = input("SQL> ").strip()
        if query_input.lower() == 'exit':
            break
        if not query_input:
            continue
            
        try:
            cur.execute(query_input)
            if query_input.lower().startswith("select"):
                rows = cur.fetchall()
                cols = [d[0] for d in cur.description] if cur.description else []
                if cols:
                    print(" | ".join(cols))
                    print("-" * 40)
                for r in rows:
                    print(r)
            else:
                conn.commit()
                print(f"Query executed. Rows affected: {cur.rowcount}")
        except Exception as e:
            print(f"Error: {e}")

def main():

    if not os.path.exists(DB_PATH):
        
        # Database Creation
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(DDL_DRIVERS)
        cur.execute(DDL_TRAFFIC_VIOLATIONS)
        cur.execute(DDL_VIOLATIONS_DETAILS)
        print("Database and tables created successfully.")

        # Data Loading
        load_csv_to_table(conn, "drivers.csv", "drivers", ["PersonID", "FirstName", "LastName", "RegistrationNumber"])
        load_csv_to_table(conn, "traffic_violations.csv", "traffic_violations", ["EventID", "Date", "PersonID", "OffenseID"])
        load_csv_to_table(conn, "violations_details.csv", "violations_details", ["IdOffense", "Offense", "Points", "Amount"])

        # Interactive Console
        interactive_console(conn)
        conn.close()
    else:
        conn = sqlite3.connect(DB_PATH)
        interactive_console(conn)
        conn.close()

if __name__ == "__main__":
    main()
