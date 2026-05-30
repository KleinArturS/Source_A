from typing import Any
from app.id_generator import IDGenerator
from app.entity_linker import find_matching_location, find_matching_npc, find_matching_faction, find_matching_thread, find_matching_event
from app.audit_log import append_audit
def clamp(v,lo=-10,hi=10): return max(lo,min(hi,v))
def add_unique(t,items):
    if isinstance(items,list):
        for x in items:
            if isinstance(x,str) and x.strip() and x.strip() not in t: t.append(x.strip())
def valid_id(id_,kind): return isinstance(id_,str) and id_.startswith(kind+'_') and id_.split('_')[-1].isdigit()
def apply_patch(data:dict[str,Any],patch:dict[str,Any],idg:IDGenerator, threshold=80, audit_path=None):
    c=data['campaign']; turn=int(c.get('turn_number',0))+1; c['turn_number']=turn; changes=[]
    def audit(t,etype=None,eid=None,details=None):
        if audit_path: append_audit(audit_path,turn,t,etype,eid,details)
    s=c.setdefault('current_scene',{}); su=patch.get('scene_update') or {}
    for k in ['location_id','time_of_day','environment','immediate_situation','current_decision_point']:
        if isinstance(su.get(k),str) and su[k].strip(): s[k]=su[k].strip(); changes.append(f'scene.{k}')
    if isinstance(su.get('active_npc_ids'),list): s['active_npc_ids']=[x for x in su['active_npc_ids'] if isinstance(x,str)]
    pc=c.setdefault('player_character',{}); pu=patch.get('player_update') or {}; add_unique(pc.setdefault('known_facts',[]),pu.get('known_facts_add')); add_unique(pc.setdefault('inventory',[]),pu.get('inventory_add'))
    wu=patch.get('world_updates') or {}; mapping={'global_facts_add':'global_facts','rumors_add':'rumors','consequences_add':'player_consequences','unknowns_add':'unknowns'}
    for src,dst in mapping.items(): add_unique(data['world'].setdefault(dst,[]),wu.get(src))
    def resolve(kind, store, update, template, finder, entity_type):
        wanted=update.get('id')
        if wanted and wanted in store: return wanted
        if wanted and wanted not in store:
            if update.get('create_if_missing') and valid_id(wanted,kind): store[wanted]=template(wanted); audit('entity_created',entity_type,wanted,{'requested_id':wanted}); return wanted
            audit('patch_rejected',entity_type,wanted,{'reason':'unknown id or invalid id'}); return None
        match,score=finder(update)
        if match: audit('entity_link',entity_type,match,{'incoming_name':update.get('name') or update.get('title') or update.get('display_name'),'score':score}); return match
        if update.get('create_if_missing'):
            new_id=idg.next_id(kind); store[new_id]=template(new_id); audit('entity_created',entity_type,new_id,{'name':update.get('name') or update.get('title')}); return new_id
        return None
    locs=data['locations'].setdefault('locations',{})
    for u in patch.get('location_updates',[]):
        id_=resolve('loc',locs,u,lambda i:{'id':i,'name':'Unnamed location','known_to_player':False,'description':'','region':None,'first_seen_turn':turn,'last_seen_turn':turn,'connected_locations':[],'known_npcs_present':[],'known_factions_present':[],'tags':[],'aliases':[],'notes':[]},lambda x:find_matching_location(x,data['locations'],threshold),'location')
        if id_:
            e=locs[id_]; e['last_seen_turn']=turn; audit('entity_update','location',id_,{})
            for k in ['name','description','region']:
                if isinstance(u.get(k),str) and u[k].strip(): e[k]=u[k].strip()
            if isinstance(u.get('known_to_player'),bool): e['known_to_player']=u['known_to_player']
            for src,dst in [('tags_add','tags'),('notes_add','notes'),('connected_locations_add','connected_locations'),('known_npcs_present_add','known_npcs_present'),('known_factions_present_add','known_factions_present')]: add_unique(e.setdefault(dst,[]),u.get(src))
    npcs=data['npcs'].setdefault('npcs',{})
    for u in patch.get('npc_updates',[]):
        id_=resolve('npc',npcs,u,lambda i:{'id':i,'name':'Unknown NPC','known_to_player':False,'display_name':'Unknown figure','description':'','first_seen_turn':turn,'last_seen_turn':turn,'current_location_id':None,'status':'unknown','attitude_to_player':'unknown','trust':0,'fear':0,'respect':0,'hostility':0,'interest':0,'knows_about_player':[],'suspicions':[],'promises':[],'threats':[],'notes':[]},lambda x:find_matching_npc(x,data['npcs'],threshold),'npc')
        if id_:
            e=npcs[id_]; e['last_seen_turn']=turn; audit('entity_update','npc',id_,{})
            for k in ['name','display_name','description','current_location_id','status','attitude_to_player']:
                if isinstance(u.get(k),str) and u[k].strip(): e[k]=u[k].strip()
            for rel in ['trust','fear','respect','hostility','interest']:
                if isinstance(u.get(rel+'_delta'),int): e[rel]=clamp(e.get(rel,0)+u[rel+'_delta'])
            for src,dst in [('knows_about_player_add','knows_about_player'),('suspicions_add','suspicions'),('promises_add','promises'),('threats_add','threats'),('notes_add','notes')]: add_unique(e.setdefault(dst,[]),u.get(src))
    facs=data['factions'].setdefault('factions',{})
    for u in patch.get('faction_updates',[]):
        id_=resolve('fac',facs,u,lambda i:{'id':i,'name':'Unknown faction','known_to_player':False,'description':'','relationship_to_player':'unknown','awareness_of_player':'unknown','fear':0,'hostility':0,'interest':0,'known_goals':[],'known_resources':[],'suspicions':[],'active_plans':[],'notes':[]},lambda x:find_matching_faction(x,data['factions'],threshold),'faction')
        if id_:
            e=facs[id_]; audit('entity_update','faction',id_,{})
            for k in ['name','description','relationship_to_player','awareness_of_player']:
                if isinstance(u.get(k),str) and u[k].strip(): e[k]=u[k].strip()
            if isinstance(u.get('known_to_player'),bool): e['known_to_player']=u['known_to_player']
            for rel in ['fear','hostility','interest']:
                if isinstance(u.get(rel+'_delta'),int): e[rel]=clamp(e.get(rel,0)+u[rel+'_delta'])
            for src,dst in [('known_goals_add','known_goals'),('known_resources_add','known_resources'),('suspicions_add','suspicions'),('active_plans_add','active_plans'),('notes_add','notes')]: add_unique(e.setdefault(dst,[]),u.get(src))
    th=data['threads'].setdefault('threads',{})
    for u in patch.get('thread_updates',[]):
        id_=resolve('thr',th,u,lambda i:{'id':i,'title':'Untitled thread','description':'','status':'open','created_turn':turn,'updated_turn':turn,'urgency':'low','related_npcs':[],'related_factions':[],'related_locations':[],'known_to_player':True,'consequences_if_ignored':None,'notes':[]},lambda x:find_matching_thread(x,data['threads'],threshold),'thread')
        if id_:
            e=th[id_]; e['updated_turn']=turn; audit('entity_update','thread',id_,{})
            for k in ['title','description','status','urgency','consequences_if_ignored']:
                if isinstance(u.get(k),str) and u[k].strip(): e[k]=u[k].strip()
            if isinstance(u.get('known_to_player'),bool): e['known_to_player']=u['known_to_player']
            for src,dst in [('related_npcs_add','related_npcs'),('related_factions_add','related_factions'),('related_locations_add','related_locations'),('notes_add','notes')]: add_unique(e.setdefault(dst,[]),u.get(src))
    ev=data['events'].setdefault('events',{})
    for u in patch.get('event_updates',[]):
        id_=resolve('evt',ev,u,lambda i:{'id':i,'title':'Untitled event','description':'','status':'unknown','turn_created':turn,'turn_due':None,'related_threads':[],'related_npcs':[],'related_factions':[],'related_locations':[],'player_involvement':None,'notes':[]},lambda x:find_matching_event(x,data['events'],threshold),'event')
        if id_:
            e=ev[id_]; audit('entity_update','event',id_,{})
            for k in ['title','description','status','player_involvement']:
                if isinstance(u.get(k),str) and u[k].strip(): e[k]=u[k].strip()
            if isinstance(u.get('turn_due'),int) and u['turn_due']>=turn: e['turn_due']=u['turn_due']
            for src,dst in [('related_threads_add','related_threads'),('related_npcs_add','related_npcs'),('related_factions_add','related_factions'),('related_locations_add','related_locations'),('notes_add','notes')]: add_unique(e.setdefault(dst,[]),u.get(src))
    if isinstance(patch.get('state_changes_summary'),str): c['last_state_summary']=patch['state_changes_summary']
    return data,'; '.join(changes) or 'Patch applied.'
