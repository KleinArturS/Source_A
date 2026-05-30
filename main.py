from __future__ import annotations
import sys, tempfile
from pathlib import Path
from app.config import load_config, AppConfig
from app.game_loop import GameLoop
def self_test():
    from app.schema_exporter import get_llm_response_json_schema
    from app.llm_client import MockLLMClient
    from app.structured_response_parser import parse_llm_response, response_to_patch
    from app.patch_applier import apply_patch
    from app.id_generator import IDGenerator
    from app.world_state_manager import WorldStateManager
    from app.entity_linker import find_matching_location
    from app.inspect_commands import inspect_location
    from app.summary_manager import load_or_create_rolling_summary, update_rolling_summary
    from app.memory_retriever import add_turn_memory, retrieve_relevant_memories
    from app.audit_log import read_recent_audit
    from app.game_service import GameService
    with tempfile.TemporaryDirectory() as td:
        root=Path(td); data=root/'data'; cfg=AppConfig(root,data,data/'campaign_state.json',data/'session_log.jsonl',data/'world_state.json',data/'npc_ledger.json',data/'faction_ledger.json',data/'location_registry.json',data/'thread_tracker.json',data/'event_timeline.json',data/'id_counters.json',data/'last_llm_response.json',data/'memory_index.json',data/'rolling_summary.json',data/'audit_log.jsonl','mock',None,'gpt-4o-mini',1,True,False,data/'llm_response_schema.json',80,4000,5,5,3000)
        mgr=WorldStateManager(cfg); world=mgr.load_all(); assert 'properties' in get_llm_response_json_schema()
        ok,parsed,err=parse_llm_response(MockLLMClient(False).generate('x')); assert ok and parsed
        assert not parse_llm_response(MockLLMClient(True).generate('x'))[0]
        assert find_matching_location({'name':'unknown forest edge'},world['locations'],80)[0]=='loc_0001'
        assert find_matching_location({'name':'Crystal Palace'},world['locations'],80)[0] is None
        idg=IDGenerator(cfg.id_counters_path); world,_=apply_patch(world,response_to_patch(parsed),idg,80,cfg.audit_log_path); assert len(world['locations']['locations'])==1
        assert 'loc_0001' in inspect_location('loc_0001',world['locations'])
        summary=load_or_create_rolling_summary(cfg.rolling_summary_path); summary=update_rolling_summary(summary,world,parsed,1,4000); assert summary['last_updated_turn']==1
        idx={'entries':[]}; idx=add_turn_memory(idx,1,'forest smoke settlement'); bundle={**world,'memory_index':idx}; assert retrieve_relevant_memories('smoke',world['campaign'],bundle,summary,5,3000)
        assert read_recent_audit(cfg.audit_log_path,10)
        svc=GameService(cfg); snap=svc.snapshot(); assert 'campaign_state' in snap and 'recent_log' in snap
        result=svc.process_player_action('look toward the smoke'); assert result['ok'] and 'narration' in result
        assert svc.run_console_command('/summary')['ok']
        assert isinstance(svc.manager.read_recent_log(5), list)
        assert not svc.reset('NO')['ok']
    print('SELF TEST PASSED')
def main():
    if '--self-test' in sys.argv: self_test(); return
    GameLoop(load_config()).run()
if __name__=='__main__': main()
