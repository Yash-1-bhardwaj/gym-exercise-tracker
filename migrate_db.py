import sqlite3
import os

db_path = os.path.join('instance', 'app.db')

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

columns_to_add = [
    ("gender", "VARCHAR(20)"),
    ("age", "INTEGER"),
    ("weight", "FLOAT"),
    ("height", "FLOAT")
]

for col_name, col_type in columns_to_add:
    try:
        cursor.execute(f"ALTER TABLE user ADD COLUMN {col_name} {col_type}")
        print(f"Successfully added column {col_name}")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower():
            print(f"Column {col_name} already exists.")
        else:
            print(f"Error adding {col_name}: {e}")

conn.commit()
conn.close()
print("Migration completed.")
