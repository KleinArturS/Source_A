import json
from typing import Any
from app.schema_exporter import get_schema_for_prompt
SYSTEM_RULES="""You are the narrator and game master for a long-form interactive text RPG.
The application stores the true world state. Use the provided rolling summary and relevant memories as continuity context.
Do not treat retrieved memories as new events; they are past context. If a memory conflicts with current state, current state wins.
Do not create duplicate entities if an existing entity is referenced. Return only JSON. The JSON must validate against the provided schema."""
def build_prompt(data:dict[str,Any],player_action:str,rolling_summary=None,relevant_memories=None):
    c=data['campaign']; s=c.get('current_scene',{}); loc=data['locations'].get('locations',{}).get(s.get('location_id'),{})
    active={nid:data['npcs'].get('npcs',{}).get(nid) for nid in s.get('active_npc_ids',[]) if nid in data['npcs'].get('npcs',{})}
    threads={k:v for k,v in data['threads'].get('threads',{}).items() if v.get('status') in {'open','advanced'}}
    events={k:v for k,v in data['events'].get('events',{}).items() if v.get('status') in {'approaching','unknown'}}
    return json.dumps({'SYSTEM RULES':SYSTEM_RULES,'CURRENT CAMPAIGN STATE':c,'ROLLING SUMMARY':rolling_summary or {},'ACTIVE ENTITIES IN SCENE':{'location':loc,'npcs':active},'RELEVANT MEMORIES':relevant_memories or [],'OPEN THREADS':threads,'UPCOMING/ACTIVE EVENTS':events,'PLAYER ACTION':player_action,'JSON RESPONSE CONTRACT':'Return a single JSON object matching the JSON Schema exactly.','JSON SCHEMA':json.loads(get_schema_for_prompt())},ensure_ascii=False,indent=2)
def build_repair_prompt(raw_response,error,schema): return json.dumps({'task':'Repair invalid response. Return only valid JSON.','validation_error':error,'invalid_response':raw_response,'json_schema':json.loads(schema)},ensure_ascii=False,indent=2)
