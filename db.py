import sqlite3

DB_PATH = "usecases.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS usecases (
            id TEXT PRIMARY KEY,
            title TEXT,
            body TEXT,
            ai_tool TEXT,
            time_saved_minutes INTEGER
        )
        """
    )
    # Migration — fix existing TEXT column to INTEGER
    conn.execute("""
        UPDATE usecases 
        SET time_saved_minutes = CAST(time_saved_minutes AS INTEGER)
        WHERE typeof(time_saved_minutes) = 'text'
    """)
    conn.commit()
    conn.close()
