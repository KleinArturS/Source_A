import json, os
from pathlib import Path
from app.schemas import STARTER_ID_COUNTERS
PREFIX={'npc':'npc','fac':'fac','loc':'loc','thr':'thr','evt':'evt'}
class IDGenerator:
    def __init__(self,path:Path): self.path=path; self.path.parent.mkdir(parents=True,exist_ok=True); self.counters=self._load()
    def _load(self):
        if not self.path.exists(): self._save(dict(STARTER_ID_COUNTERS)); return dict(STARTER_ID_COUNTERS)
        try: raw=json.loads(self.path.read_text(encoding='utf-8')); return {k:int(raw.get(k,v)) for k,v in STARTER_ID_COUNTERS.items()}
        except Exception: return dict(STARTER_ID_COUNTERS)
    def next_id(self,kind): self.counters[kind]+=1; self._save(self.counters); return f'{PREFIX[kind]}_{self.counters[kind]:04d}'
    def observe_existing_ids(self,ledgers):
        for ledger in ledgers:
            for bucket in ['npcs','factions','locations','threads','events']:
                for id_ in (ledger.get(bucket,{}) if isinstance(ledger,dict) else {}):
                    for kind,p in PREFIX.items():
                        if id_.startswith(p+'_'):
                            try: self.counters[kind]=max(self.counters[kind],int(id_.split('_',1)[1]))
                            except ValueError: pass
        self._save(self.counters)
    def _save(self,c):
        tmp=self.path.with_suffix('.json.tmp'); tmp.write_text(json.dumps(c,indent=2)+'\n',encoding='utf-8'); os.replace(tmp,self.path)
