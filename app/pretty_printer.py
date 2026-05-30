import json
def show_state(d):
    c=d['campaign']; s=c.get('current_scene',{}); loc=d['locations'].get('locations',{}).get(s.get('location_id'),{})
    print(f"Turn: {c.get('turn_number')} | Campaign: {c.get('campaign_title')}"); print(f"Scene: {s.get('immediate_situation')}"); print(f"Location: {loc.get('name',s.get('location_id'))} ({s.get('location_id')})"); print(f"Decision point: {s.get('current_decision_point')}")
def show_world(d): print(json.dumps(d['world'],ensure_ascii=False,indent=2))
def _show(items,title,fmt):
    print(title+':'); rows=list(items.values())
    if not rows: print('- none')
    for e in rows: print('- '+fmt(e))
def show_npcs(d): _show(d['npcs'].get('npcs',{}),'NPCs',lambda e:f"{e['id']} | {e.get('name')} trust={e.get('trust')}")
def show_factions(d): _show(d['factions'].get('factions',{}),'Factions',lambda e:f"{e['id']} | {e.get('name')}")
def show_locations(d): _show(d['locations'].get('locations',{}),'Locations',lambda e:f"{e['id']} | {e.get('name')} | {e.get('description')}")
def show_threads(d): _show(d['threads'].get('threads',{}),'Threads',lambda e:f"{e['id']} | {e.get('status')} | {e.get('title')}")
def show_events(d): _show(d['events'].get('events',{}),'Events',lambda e:f"{e['id']} | {e.get('status')} | {e.get('title')}")
def show_log(rows):
    if not rows: print('Log is empty.'); return
    for r in rows:
        n=(r.get('narration') or '')[:300]
        print(f"Turn {r.get('turn_number')}: {r.get('player_action')} | valid={r.get('structured_response_valid')} retry={r.get('retry_used')} patch={r.get('patch_applied')}\n{r.get('state_changes_summary')}\n{n}")
def show_json(obj): print(json.dumps(obj,ensure_ascii=False,indent=2))
