import aiosqlite
import os
from datetime import datetime

class LogitDatabase:
    def __init__(self, db_path="data/db/logit_state.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    async def setup(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS raw_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME,
                    app_name TEXT,
                    window_title TEXT,
                    event_type TEXT,
                    metadata TEXT
                )
            ''')
            await db.commit()

    async def log_event(self, app, title, event_type, meta="{}"):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute('''
                INSERT INTO raw_events (timestamp, app_name, window_title, event_type, metadata)
                VALUES (?, ?, ?, ?, ?)
            ''', (datetime.now().isoformat(), app, title, event_type, meta))
            await db.commit()