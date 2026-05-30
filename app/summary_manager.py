import json, os
from pathlib import Path
from app.schemas import STARTER_ROLLING_SUMMARY
def load_or_create_rolling_summary(path):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    if not p.exists(): save_rolling_summary(dict(STARTER_ROLLING_SUMMARY),p)
    try: return json.loads(p.read_text(encoding='utf-8'))
    except Exception: return dict(STARTER_ROLLING_SUMMARY)
def save_rolling_summary(summary,path):
    p=Path(path); tmp=p.with_suffix(p.suffix+'.tmp'); tmp.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); os.replace(tmp,p)
def update_rolling_summary(summary, world_data, parsed_response, turn_number, max_chars=4000):
    patch=parsed_response.model_dump(mode='json') if hasattr(parsed_response,'model_dump') else parsed_response
    s=patch.get('state_changes_summary') or ''
    if s: summary['recent_scene_summary']=(summary.get('recent_scene_summary','')+f'\nTurn {turn_number}: {s}').strip()[-max_chars:]
    for fact in (patch.get('world_updates') or {}).get('global_facts_add',[]):
        if fact not in summary['important_continuity_points']: summary['important_continuity_points'].append(fact)
    active=[v.get('title') for v in world_data['threads'].get('threads',{}).values() if v.get('status') in {'open','advanced'}]
    summary['unresolved_consequences']=active[:20]; summary['last_updated_turn']=turn_number
    summary['player_known_facts_summary']='; '.join(world_data['campaign'].get('player_character',{}).get('known_facts',[])[:20])
    summary['location_summary']='; '.join(v.get('name','') for v in world_data['locations'].get('locations',{}).values())[:500]
    return summary
