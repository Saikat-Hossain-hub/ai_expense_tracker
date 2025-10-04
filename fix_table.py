import sqlite3

DATABASE = "database.db"

def reset_tables():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()

    # Delete all rows from expenses table and reset auto-increment
    c.execute("DELETE FROM expenses")
    c.execute("DELETE FROM sqlite_sequence WHERE name='expenses'")

    # Delete all rows from limits table and reset auto-increment
    c.execute("DELETE FROM limits")
    c.execute("DELETE FROM sqlite_sequence WHERE name='limits'")

    conn.commit()
    conn.close()
    print("✅ All data deleted and auto-increment reset successfully!")

if __name__ == "__main__":
    reset_tables()
