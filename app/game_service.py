from __future__ import annotations
import json
from app.config import load_config, AppConfig
from app.id_generator import IDGenerator
from app.llm_client import create_llm_client
from app.patch_applier import apply_patch
from app.prompt_builder import build_prompt
from app.retry_handler import retry_parse_if_needed
from app.schema_exporter import get_llm_response_json_schema, save_schema_to_file
from app.schemas import LogEntry, utc_now_iso
from app.structured_response_parser import parse_llm_response, response_to_patch
from app.validators import validate_player_action
from app.world_state_manager import WorldStateManager
from app.summary_manager import load_or_create_rolling_summary, save_rolling_summary, update_rolling_summary
from app.memory_retriever import load_memory_index, save_memory_index, add_turn_memory, retrieve_relevant_memories
from app.audit_log import append_audit, read_recent_audit
from app.inspect_commands import inspect_npc, inspect_faction, inspect_location, inspect_thread, inspect_event
FALLBACK='The scene continues, but the world state was not updated because the model returned an invalid structured response.'
class GameService:
    def __init__(self, config: AppConfig|None=None):
        self.config=config or load_config(); self.manager=WorldStateManager(self.config); self.data=self.manager.load_all(); self.idg=IDGenerator(self.config.id_counters_path); self.idg.observe_existing_ids([self.data[k] for k in ['npcs','factions','locations','threads','events']]); self.llm=create_llm_client(self.config)
    def reload(self): self.data=self.manager.load_all(); return self.data
    def _last_status(self):
        last=self.manager.load_last_llm_response() or {}; recent=self.manager.read_recent_log(1); row=recent[-1] if recent else {}
        return {'structured_response_valid':row.get('structured_response_valid',last.get('parsed_valid')),'patch_applied':row.get('patch_applied',last.get('patch_applied')),'retry_used':row.get('retry_used',False),'validation_error':row.get('validation_error',last.get('validation_error'))}
    def snapshot(self):
        self.reload(); return {'campaign_state':self.data['campaign'],'world_state':self.data['world'],'npc_ledger':self.data['npcs'],'faction_ledger':self.data['factions'],'location_registry':self.data['locations'],'thread_tracker':self.data['threads'],'event_timeline':self.data['events'],'rolling_summary':load_or_create_rolling_summary(self.config.rolling_summary_path),'memory_index':load_memory_index(str(self.config.memory_index_path)),'recent_log':self.manager.read_recent_log(10),'recent_audit':read_recent_audit(self.config.audit_log_path,10),'last_llm_response_status':self._last_status(),'llm_provider':self.llm.mode}
    def process_player_action(self, player_action:str):
        action=validate_player_action(player_action); self.reload(); summary=load_or_create_rolling_summary(self.config.rolling_summary_path); mem_index=load_memory_index(str(self.config.memory_index_path)); bundle={**self.data,'memory_index':mem_index}; memories=retrieve_relevant_memories(action,self.data['campaign'],bundle,summary,self.config.memory_retrieval_top_n,self.config.memory_retrieval_max_chars)
        raw_resp=None; validation_error=None; retry_used=False; patch_applied=False
        try: raw_resp=self.llm.generate(build_prompt(self.data,action,summary,memories),get_llm_response_json_schema())
        except Exception as e: validation_error=f'LLM API error: {e}'
        ok=False; parsed=None
        if raw_resp is not None: ok,parsed,validation_error=parse_llm_response(raw_resp)
        if not ok:
            ok,parsed,validation_error,raw_resp,retry_used=retry_parse_if_needed(self.llm,raw_resp,validation_error or 'Unknown error',self.config.llm_max_retries); append_audit(self.config.audit_log_path,self.data['campaign'].get('turn_number',0),'retry_used',details={'error':validation_error})
        if ok and parsed:
            self.data,applied=apply_patch(self.data,response_to_patch(parsed),self.idg,self.config.entity_link_threshold,self.config.audit_log_path); patch_applied=True; narration=parsed.narration; log_summary=parsed.state_changes_summary or applied; turn=int(self.data['campaign']['turn_number']); summary=update_rolling_summary(summary,self.data,parsed,turn,self.config.rolling_summary_max_chars); save_rolling_summary(summary,self.config.rolling_summary_path); mem_index=add_turn_memory(mem_index,turn,log_summary+' '+narration); save_memory_index(str(self.config.memory_index_path),mem_index)
        else:
            self.data['campaign']['turn_number']=int(self.data['campaign'].get('turn_number',0))+1; narration=FALLBACK; log_summary='No patch applied due to validation failure.'; append_audit(self.config.audit_log_path,self.data['campaign']['turn_number'],'fallback_used',details={'validation_error':validation_error})
        self.manager.save_all(self.data); self.manager.save_last_llm_response(raw_resp,ok,patch_applied,validation_error); self.manager.append_log(LogEntry(int(self.data['campaign']['turn_number']),action,narration,log_summary,ok,retry_used,patch_applied,validation_error,utc_now_iso()))
        return {'ok':True,'turn_number':self.data['campaign']['turn_number'],'narration':narration,'state_changes_summary':log_summary,'structured_response_valid':ok,'retry_used':retry_used,'patch_applied':patch_applied,'validation_error':validation_error,'snapshot':self.snapshot()}
    def run_console_command(self, command:str):
        self.reload(); parts=command.strip().split(); key=parts[0].lower() if parts else ''
        try:
            if key=='/summary': text=json.dumps(load_or_create_rolling_summary(self.config.rolling_summary_path),ensure_ascii=False,indent=2)
            elif key=='/memory': text=json.dumps(load_memory_index(str(self.config.memory_index_path)),ensure_ascii=False,indent=2)
            elif key=='/audit': text=json.dumps(read_recent_audit(self.config.audit_log_path,10),ensure_ascii=False,indent=2)
            elif key=='/validate-last': text=json.dumps(self._last_status(),ensure_ascii=False,indent=2)
            elif key=='/schema': text=f'Schema saved to {save_schema_to_file(self.config.schema_export_path)}'
            elif key=='/state': text=json.dumps(self.data['campaign'],ensure_ascii=False,indent=2)
            elif key=='/world': text=json.dumps(self.data['world'],ensure_ascii=False,indent=2)
            elif key=='/npcs': text=json.dumps(self.data['npcs'],ensure_ascii=False,indent=2)
            elif key=='/factions': text=json.dumps(self.data['factions'],ensure_ascii=False,indent=2)
            elif key=='/locations': text=json.dumps(self.data['locations'],ensure_ascii=False,indent=2)
            elif key=='/threads': text=json.dumps(self.data['threads'],ensure_ascii=False,indent=2)
            elif key=='/events': text=json.dumps(self.data['events'],ensure_ascii=False,indent=2)
            elif key=='/npc' and len(parts)>1: text=inspect_npc(parts[1],self.data['npcs'])
            elif key=='/faction' and len(parts)>1: text=inspect_faction(parts[1],self.data['factions'])
            elif key=='/location' and len(parts)>1: text=inspect_location(parts[1],self.data['locations'])
            elif key=='/thread' and len(parts)>1: text=inspect_thread(parts[1],self.data['threads'])
            elif key=='/event' and len(parts)>1: text=inspect_event(parts[1],self.data['events'])
            else: return {'ok':False,'command':command,'text':f'Unsupported command: {command}','snapshot':self.snapshot()}
            return {'ok':True,'command':command,'text':text,'snapshot':self.snapshot()}
        except Exception as e: return {'ok':False,'command':command,'text':str(e),'snapshot':self.snapshot()}
    def reset(self, confirm:str):
        if confirm!='RESET': return {'ok':False,'error':'Reset rejected: confirmation must be RESET','snapshot':self.snapshot()}
        self.data=self.manager.reset(); return {'ok':True,'snapshot':self.snapshot()}
def process_player_action(player_action:str): return GameService().process_player_action(player_action)
def get_full_game_snapshot(): return GameService().snapshot()
def run_console_command(command:str): return GameService().run_console_command(command)
