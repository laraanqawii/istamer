import json
from dataclasses import asdict, is_dataclass
TABLES={'employees','tasks','plans','versions','audit','settings','accounts','departments','skills','disruptions','scenario','notifications','confirmation_requests','availability_confirmations'}
def put(c,table,key,value):
    assert table in TABLES
    c.execute(f'INSERT INTO {table}(id,data) VALUES (?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data',(key,json.dumps(asdict(value) if is_dataclass(value) else value)))
def all_rows(c,table):
    assert table in TABLES
    return {key:json.loads(data) for key,data in c.execute(f'SELECT id,data FROM {table} ORDER BY id')}
