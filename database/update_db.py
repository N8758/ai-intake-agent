import sqlite3

conn = sqlite3.connect("database/app.db")
cursor = conn.cursor()

try:
    cursor.execute(
        "ALTER TABLE records ADD COLUMN validation_passed BOOLEAN DEFAULT 0"
    )
    print("✅ Added validation_passed")
except Exception as e:
    print("validation_passed:", e)

try:
    cursor.execute(
        "ALTER TABLE records ADD COLUMN validation_errors TEXT"
    )
    print("✅ Added validation_errors")
except Exception as e:
    print("validation_errors:", e)

conn.commit()
conn.close()

print("Database updated successfully.")