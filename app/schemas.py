from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any
STARTER_CAMPAIGN_STATE={'save_version':'0.5','campaign_title':'Untitled AI Narrative Campaign','turn_number':0,'current_scene':{'location_id':'loc_0001','time_of_day':'late afternoon','environment':'quiet, unfamiliar, with distant signs of habitation','immediate_situation':'The player character has just arrived in an unknown world.','current_decision_point':'Observe the surroundings, approach the signs of habitation, or leave the area.','active_npc_ids':[]},'player_character':{'name':None,'description':'A stranger in an unknown world.','condition':'healthy','inventory':[],'known_facts':[]},'last_state_summary':'The campaign begins at an unknown forest edge.','continuity_rules':['Do not control the player character.','Do not invent past events not in the save file.','Only describe what the player character can observe.']}
STARTER_WORLD_STATE={'save_version':'0.5','global_facts':[],'major_world_changes':[],'active_global_conditions':[],'player_consequences':[],'rumors':[],'unknowns':['It is unknown where the player character has arrived.']}
STARTER_NPC_LEDGER={'save_version':'0.5','npcs':{}}
STARTER_FACTION_LEDGER={'save_version':'0.5','factions':{}}
STARTER_LOCATION_REGISTRY={'save_version':'0.5','locations':{'loc_0001':{'id':'loc_0001','name':'Unknown forest edge','known_to_player':True,'description':'A quiet, unfamiliar forest edge with distant signs of habitation.','region':'unknown','first_seen_turn':0,'last_seen_turn':0,'connected_locations':[],'known_npcs_present':[],'known_factions_present':[],'tags':['forest','wilderness'],'aliases':['forest edge'],'notes':['Starter location.']}}}
STARTER_THREAD_TRACKER={'save_version':'0.5','threads':{'thr_0001':{'id':'thr_0001','title':'Find out where the player character has arrived','description':'The player character has arrived in an unknown world and needs orientation.','status':'open','created_turn':0,'updated_turn':0,'urgency':'medium','related_npcs':[],'related_factions':[],'related_locations':['loc_0001'],'known_to_player':True,'consequences_if_ignored':'The player may remain lost.','notes':[]}}}
STARTER_EVENT_TIMELINE={'save_version':'0.5','events':{}}
STARTER_ID_COUNTERS={'npc':0,'fac':0,'loc':1,'thr':1,'evt':0}
STARTER_MEMORY_INDEX={'index_version':'0.5','last_indexed_turn':0,'entries':[]}
STARTER_ROLLING_SUMMARY={'summary_version':'0.5','last_updated_turn':0,'campaign_summary':'The campaign has just begun.','recent_scene_summary':'','important_continuity_points':[],'unresolved_consequences':[],'player_known_facts_summary':'','npc_relationship_summary':'','location_summary':''}
@dataclass(slots=True)
class LogEntry:
    turn_number:int; player_action:str; narration:str; state_changes_summary:str; structured_response_valid:bool; retry_used:bool; patch_applied:bool; validation_error:str|None; timestamp:str
    def to_dict(self)->dict[str,Any]: return asdict(self)
def utc_now_iso(): return datetime.now(timezone.utc).isoformat()
