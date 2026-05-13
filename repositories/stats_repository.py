import sqlite3
from db import get_db


def get_stats() -> dict:
    conn = get_db()
    
    # Total time saved across all use cases
    total_row = conn.execute("""
        SELECT COALESCE(SUM(CAST(time_saved_minutes AS INTEGER)), 0) as total_time_saved
        FROM usecases
    """).fetchone()

    # Count and total time saved per AI tool
    tool_rows = conn.execute("""
        SELECT 
            ai_tool,
            COUNT(*) as use_case_count,
            COALESCE(SUM(CAST(time_saved_minutes AS INTEGER)), 0) as total_time_saved
        FROM usecases
        GROUP BY ai_tool
        ORDER BY total_time_saved DESC
    """).fetchall()

    conn.close()

    return {
        "total_time_saved": total_row["total_time_saved"],
        "per_tool": [dict(row) for row in tool_rows]
    }
