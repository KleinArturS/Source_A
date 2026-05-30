import json
from datetime import datetime, timezone
from pathlib import Path
def append_audit(path, turn_number, type_, entity_type=None, entity_id=None, details=None):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    row={'timestamp':datetime.now(timezone.utc).isoformat(),'turn_number':turn_number,'type':type_,'entity_type':entity_type,'entity_id':entity_id,'details':details or {}}
    with p.open('a',encoding='utf-8') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
def read_recent_audit(path, limit=10):
    p=Path(path)
    if not p.exists(): return []
    rows=[]
    for line in p.read_text(encoding='utf-8').splitlines()[-limit:]:
        try: rows.append(json.loads(line))
        except Exception: rows.append({'raw':line})
    return rows
