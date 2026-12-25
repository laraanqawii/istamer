import sqlite3
from pathlib import Path
from contextlib import contextmanager
class Database:
    def __init__(self,path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.transaction() as c:
            for table in ('employees','tasks','plans','versions','audit','settings','accounts','departments','skills','disruptions','scenario','notifications','confirmation_requests','availability_confirmations'):
                c.execute(f'CREATE TABLE IF NOT EXISTS {table} (id TEXT PRIMARY KEY, data TEXT NOT NULL)')
    @contextmanager
    def transaction(self):
        c=sqlite3.connect(self.path,timeout=10)
        try:
            c.execute('BEGIN IMMEDIATE'); yield c; c.commit()
        except BaseException:
            c.rollback(); raise
        finally: c.close()
