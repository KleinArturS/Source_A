import json
def card(title, obj):
    if not obj: return f'Entity not found: {title}'
    lines=[f'{title}', '-'*len(title)]
    for k,v in obj.items():
        if isinstance(v,(list,dict)): v=json.dumps(v,ensure_ascii=False)
        lines.append(f'{k}: {v}')
    return '\n'.join(lines)
def inspect_npc(id_, ledger): return card(id_, ledger.get('npcs',{}).get(id_))
def inspect_faction(id_, ledger): return card(id_, ledger.get('factions',{}).get(id_))
def inspect_location(id_, reg): return card(id_, reg.get('locations',{}).get(id_))
def inspect_thread(id_, tracker): return card(id_, tracker.get('threads',{}).get(id_))
def inspect_event(id_, timeline): return card(id_, timeline.get('events',{}).get(id_))
