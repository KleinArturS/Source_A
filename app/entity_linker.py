import re
PUNCT = ".,;:!?()[]{}\"'"
ARTICLES={'the','a','an'}
def normalize_name(value:str)->str:
    s=''.join(' ' if c in PUNCT else c for c in str(value).lower().strip())
    words=[w for w in re.sub(r'\s+',' ',s).split() if w not in ARTICLES]
    return ' '.join(words)
def words(s): return set(normalize_name(s).split())
def best_match(update, items, name_keys, threshold):
    uid=update.get('id')
    if isinstance(uid,str) and uid in items: return uid,100
    inc_names=[update.get(k) for k in name_keys if update.get(k)]
    inc_norm=[normalize_name(x) for x in inc_names if x]
    inc_tags=set(update.get('tags_add') or update.get('tags') or [])
    inc_region=update.get('region') or update.get('current_location_id')
    inc_desc=' '.join([str(update.get('description') or ''), str(update.get('notes_add') or '')])
    best=(None,0)
    for id_,e in items.items():
        score=0; existing=[]
        for k in ['name','display_name','title']:
            if e.get(k): existing.append(e[k])
        existing += e.get('aliases',[]) if isinstance(e.get('aliases'),list) else []
        ex_norm=[normalize_name(x) for x in existing]
        for a in inc_norm:
            if a and a in ex_norm: score=max(score,90)
            elif any(a and (a in b or b in a) for b in ex_norm): score=max(score,60)
        score += min(len(inc_tags.intersection(set(e.get('tags',[]))))*5,20)
        if inc_region and inc_region in {e.get('region'),e.get('current_location_id')}: score+=10
        score += min(len(words(inc_desc).intersection(words(e.get('description',''))))*3,15)
        if score>best[1]: best=(id_,score)
    return best if best[1]>=threshold else (None,best[1])
def find_matching_location(update, reg, threshold): return best_match(update, reg.get('locations',{}), ['name'], threshold)
def find_matching_npc(update, ledger, threshold): return best_match(update, ledger.get('npcs',{}), ['name','display_name'], threshold)
def find_matching_faction(update, ledger, threshold): return best_match(update, ledger.get('factions',{}), ['name'], threshold)
def find_matching_thread(update, tracker, threshold): return best_match(update, tracker.get('threads',{}), ['title'], threshold)
def find_matching_event(update, timeline, threshold): return best_match(update, timeline.get('events',{}), ['title'], threshold)
