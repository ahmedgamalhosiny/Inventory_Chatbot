import sqlite3
import os


DB_FILE = os.path.join(os.path.dirname(__file__), "database", "inventory.db")

def get_connection():
    """Creates and returns a connection to the SQLite database."""
    return sqlite3.connect(DB_FILE, check_same_thread=False)


def execute_query(query: str) -> dict:
    """
    Executes a raw SQL string against the database.
    
    Returns the exact SQLite error message if it fails, allowing LangGraph
    to pass it back to the LLM for self-correction.
    """
    conn = get_connection()
    conn.row_factory = sqlite3.Row 
    cursor = conn.cursor()
    
    try:
        cursor.execute(query)
        # If it's a SELECT query, we want to return the rows.
        if query.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            results = [dict(row) for row in rows]
            return {"success": True, "data": results, "error": None}
        else:
            conn.commit()
            return {"success": True, "data": "Query executed successfully.", "error": None}
            
    except sqlite3.Error as e:
        return {"success": False, "data": None, "error": str(e)}
        
    finally:
        conn.close()

def get_schema_description() -> str:
    """
    Dynamically generates a description of the database schema by querying
    the sqlite_master table.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = [row[0] for row in cursor.fetchall()]
        
        schema_desc = "Database Schema:\n\n"
        for table_name in tables:
            # Get column info for each table
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            # Format: TableName (Col1, Col2 [PK], Col3 [FK], ...)
            # PRAGMA table_info returns (id, name, type, notnull, default_value, pk)
            col_list = []
            for col in columns:
                col_name = col[1]
                is_pk = " [PK]" if col[5] else ""
                col_list.append(f"{col_name}{is_pk}")
            
            schema_desc += f"{table_name} ({', '.join(col_list)})\n"
        
        return schema_desc
    except sqlite3.Error as e:
        return f"Error fetching schema: {e}"
    finally:
        conn.close()
