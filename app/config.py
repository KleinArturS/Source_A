from __future__ import annotations
import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv
@dataclass(frozen=True,slots=True)
class AppConfig:
    root_dir:Path; data_dir:Path; state_path:Path; log_path:Path; world_state_path:Path; npc_ledger_path:Path; faction_ledger_path:Path; location_registry_path:Path; thread_tracker_path:Path; event_timeline_path:Path; id_counters_path:Path; last_llm_response_path:Path; memory_index_path:Path; rolling_summary_path:Path; audit_log_path:Path
    llm_provider:str; openai_api_key:str|None; openai_model:str; llm_max_retries:int; llm_use_structured_outputs:bool; mock_invalid_json:bool; schema_export_path:Path
    entity_link_threshold:int; rolling_summary_max_chars:int; recent_memory_turns:int; memory_retrieval_top_n:int; memory_retrieval_max_chars:int
    @property
    def effective_provider(self): return 'openai' if self.llm_provider=='openai' and self.openai_api_key else 'mock'
def _b(n,d): return os.getenv(n,str(d)).lower() in {'1','true','yes','on'}
def _i(n,d):
    try: return int(os.getenv(n,str(d)))
    except ValueError: return d
def load_config():
    root=Path(__file__).resolve().parents[1]; load_dotenv(root/'.env'); data=root/'data'; sp=Path(os.getenv('SCHEMA_EXPORT_PATH','data/llm_response_schema.json')); sp=sp if sp.is_absolute() else root/sp
    return AppConfig(root,data,data/'campaign_state.json',data/'session_log.jsonl',data/'world_state.json',data/'npc_ledger.json',data/'faction_ledger.json',data/'location_registry.json',data/'thread_tracker.json',data/'event_timeline.json',data/'id_counters.json',data/'last_llm_response.json',data/'memory_index.json',data/'rolling_summary.json',data/'audit_log.jsonl',os.getenv('LLM_PROVIDER','mock').lower(),os.getenv('OPENAI_API_KEY') or None,os.getenv('OPENAI_MODEL','gpt-4o-mini'),max(0,_i('LLM_MAX_RETRIES',1)),_b('LLM_USE_STRUCTURED_OUTPUTS',True),_b('MOCK_INVALID_JSON',False),sp,_i('ENTITY_LINK_THRESHOLD',80),_i('ROLLING_SUMMARY_MAX_CHARS',4000),_i('RECENT_MEMORY_TURNS',5),_i('MEMORY_RETRIEVAL_TOP_N',5),_i('MEMORY_RETRIEVAL_MAX_CHARS',3000))
