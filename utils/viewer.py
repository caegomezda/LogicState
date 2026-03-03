import sqlite3
import pandas as pd # Si no lo tienes: py -m pip install pandas

def view_last_logs(limit=10):
    conn = sqlite3.connect("data/db/logit_state.db")
    query = f"SELECT timestamp, app_name, event_type, window_title FROM raw_events ORDER BY id DESC LIMIT {limit}"
    df = pd.read_sql_query(query, conn)
    print("\n--- ÚLTIMOS REGISTROS DE ACTIVIDAD ---")
    print(df.to_string(index=False))
    conn.close()

if __name__ == "__main__":
    view_last_logs()