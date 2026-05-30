import json, os, shutil
from copy import deepcopy
from pathlib import Path
from typing import Any
from app.config import AppConfig
from app.schemas import *
class WorldStateManager:
    def __init__(self,config:AppConfig): self.config=config; self.config.data_dir.mkdir(parents=True,exist_ok=True)
    def ensure_data_files(self):
        for p,s in self._starters().items():
            if not p.exists(): self._write(p,s)
            else: self._read(p,s)
        self.config.log_path.touch(exist_ok=True); self.config.audit_log_path.touch(exist_ok=True)
        if not self.config.last_llm_response_path.exists(): self._write(self.config.last_llm_response_path,{'raw_response':None,'parsed_valid':False,'patch_applied':False,'validation_error':'No response yet'})
    def load_all(self):
        self.ensure_data_files(); return {'campaign':self._read(self.config.state_path,deepcopy(STARTER_CAMPAIGN_STATE)),'world':self._read(self.config.world_state_path,deepcopy(STARTER_WORLD_STATE)),'npcs':self._read(self.config.npc_ledger_path,deepcopy(STARTER_NPC_LEDGER)),'factions':self._read(self.config.faction_ledger_path,deepcopy(STARTER_FACTION_LEDGER)),'locations':self._read(self.config.location_registry_path,deepcopy(STARTER_LOCATION_REGISTRY)),'threads':self._read(self.config.thread_tracker_path,deepcopy(STARTER_THREAD_TRACKER)),'events':self._read(self.config.event_timeline_path,deepcopy(STARTER_EVENT_TIMELINE))}
    def save_all(self,d):
        for k,p in {'campaign':self.config.state_path,'world':self.config.world_state_path,'npcs':self.config.npc_ledger_path,'factions':self.config.faction_ledger_path,'locations':self.config.location_registry_path,'threads':self.config.thread_tracker_path,'events':self.config.event_timeline_path}.items(): self._write(p,d[k])
    def append_log(self,e):
        with self.config.log_path.open('a',encoding='utf-8') as f: f.write(json.dumps(e.to_dict(),ensure_ascii=False)+'\n')
    def read_recent_log(self,limit=5):
        if not self.config.log_path.exists(): return []
        out=[]
        for line in self.config.log_path.read_text(encoding='utf-8').splitlines()[-limit:]:
            try: out.append(json.loads(line))
            except Exception: out.append({'raw':line})
        return out
    def save_last_llm_response(self,raw,valid,applied,error): self._write(self.config.last_llm_response_path,{'raw_response':raw,'parsed_valid':valid,'patch_applied':applied,'validation_error':error})
    def load_last_llm_response(self): return self._read(self.config.last_llm_response_path,{}) if self.config.last_llm_response_path.exists() else None
    def reset(self):
        for p,s in self._starters().items(): self._write(p,s)
        self.config.log_path.write_text('',encoding='utf-8'); self.config.audit_log_path.write_text('',encoding='utf-8'); return self.load_all()
    def _starters(self): return {self.config.state_path:deepcopy(STARTER_CAMPAIGN_STATE),self.config.world_state_path:deepcopy(STARTER_WORLD_STATE),self.config.npc_ledger_path:deepcopy(STARTER_NPC_LEDGER),self.config.faction_ledger_path:deepcopy(STARTER_FACTION_LEDGER),self.config.location_registry_path:deepcopy(STARTER_LOCATION_REGISTRY),self.config.thread_tracker_path:deepcopy(STARTER_THREAD_TRACKER),self.config.event_timeline_path:deepcopy(STARTER_EVENT_TIMELINE),self.config.id_counters_path:deepcopy(STARTER_ID_COUNTERS),self.config.memory_index_path:deepcopy(STARTER_MEMORY_INDEX),self.config.rolling_summary_path:deepcopy(STARTER_ROLLING_SUMMARY)}
    def _read(self,p:Path,fallback:Any):
        try: return json.loads(p.read_text(encoding='utf-8'))
        except Exception:
            if p.exists(): shutil.copy2(p,p.with_suffix(p.suffix+'.broken'))
            self._write(p,fallback); return fallback
    def _write(self,p:Path,obj):
        p.parent.mkdir(parents=True,exist_ok=True); tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); os.replace(tmp,p)
