from __future__ import annotations
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, ConfigDict

class StrictBase(BaseModel):
    model_config = ConfigDict(extra="ignore")
class SceneUpdate(StrictBase):
    location_id: Optional[str]=None; time_of_day: Optional[str]=None; environment: Optional[str]=None; immediate_situation: Optional[str]=None; current_decision_point: Optional[str]=None; active_npc_ids: List[str]=Field(default_factory=list)
class PlayerUpdate(StrictBase):
    condition: Optional[str]=None; inventory_add: List[str]=Field(default_factory=list); inventory_remove: List[str]=Field(default_factory=list); known_facts_add: List[str]=Field(default_factory=list)
class WorldUpdates(StrictBase):
    global_facts_add: List[str]=Field(default_factory=list); rumors_add: List[str]=Field(default_factory=list); consequences_add: List[str]=Field(default_factory=list); unknowns_add: List[str]=Field(default_factory=list)
class NPCUpdate(StrictBase):
    id: Optional[str]=None; create_if_missing: bool=True; name: Optional[str]=None; known_to_player: bool=False; display_name: Optional[str]=None; description: Optional[str]=None; current_location_id: Optional[str]=None; status: Optional[str]=None; attitude_to_player: Optional[str]=None; trust_delta:int=0; fear_delta:int=0; respect_delta:int=0; hostility_delta:int=0; interest_delta:int=0; knows_about_player_add: List[str]=Field(default_factory=list); suspicions_add: List[str]=Field(default_factory=list); promises_add: List[str]=Field(default_factory=list); threats_add: List[str]=Field(default_factory=list); notes_add: List[str]=Field(default_factory=list)
class FactionUpdate(StrictBase):
    id: Optional[str]=None; create_if_missing: bool=True; name: Optional[str]=None; known_to_player: bool=False; description: Optional[str]=None; relationship_to_player: Optional[str]=None; awareness_of_player: Optional[str]=None; fear_delta:int=0; hostility_delta:int=0; interest_delta:int=0; known_goals_add: List[str]=Field(default_factory=list); known_resources_add: List[str]=Field(default_factory=list); suspicions_add: List[str]=Field(default_factory=list); active_plans_add: List[str]=Field(default_factory=list); notes_add: List[str]=Field(default_factory=list)
class LocationUpdate(StrictBase):
    id: Optional[str]=None; create_if_missing: bool=True; name: Optional[str]=None; known_to_player: bool=False; description: Optional[str]=None; region: Optional[str]=None; connected_locations_add: List[str]=Field(default_factory=list); known_npcs_present_add: List[str]=Field(default_factory=list); known_factions_present_add: List[str]=Field(default_factory=list); tags_add: List[str]=Field(default_factory=list); notes_add: List[str]=Field(default_factory=list)
class ThreadUpdate(StrictBase):
    id: Optional[str]=None; create_if_missing: bool=True; title: Optional[str]=None; description: Optional[str]=None; status: Optional[Literal['open','advanced','resolved','failed','dormant']]=None; urgency: Optional[Literal['low','medium','high','critical']]=None; related_npcs_add: List[str]=Field(default_factory=list); related_factions_add: List[str]=Field(default_factory=list); related_locations_add: List[str]=Field(default_factory=list); known_to_player: bool=True; consequences_if_ignored: Optional[str]=None; notes_add: List[str]=Field(default_factory=list)
class EventUpdate(StrictBase):
    id: Optional[str]=None; create_if_missing: bool=True; title: Optional[str]=None; description: Optional[str]=None; status: Optional[Literal['happened','approaching','delayed','altered','prevented','cancelled','unknown']]=None; turn_due: Optional[int]=None; related_threads_add: List[str]=Field(default_factory=list); related_npcs_add: List[str]=Field(default_factory=list); related_factions_add: List[str]=Field(default_factory=list); related_locations_add: List[str]=Field(default_factory=list); player_involvement: Optional[str]=None; notes_add: List[str]=Field(default_factory=list)
class LLMGameResponse(StrictBase):
    narration: str = Field(min_length=1)
    scene_update: SceneUpdate=Field(default_factory=SceneUpdate); player_update: PlayerUpdate=Field(default_factory=PlayerUpdate); world_updates: WorldUpdates=Field(default_factory=WorldUpdates)
    npc_updates: List[NPCUpdate]=Field(default_factory=list); faction_updates: List[FactionUpdate]=Field(default_factory=list); location_updates: List[LocationUpdate]=Field(default_factory=list); thread_updates: List[ThreadUpdate]=Field(default_factory=list); event_updates: List[EventUpdate]=Field(default_factory=list)
    state_changes_summary: str=''
