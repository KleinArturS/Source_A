import json, re, os
STOP={'the','a','an','and','or','to','of','in','i','you','is','are','am','я','и','в','на','к','у','с'}
def norm_words(text): return [w for w in re.findall(r'[\w]+',str(text).lower(),flags=re.UNICODE) if w not in STOP and len(w)>1]
def score_text(q, text): return sum(5 for w in q if w in str(text).lower())
def retrieve_relevant_memories(player_action, campaign_state, world_bundle, rolling_summary, limit, max_chars):
    q=norm_words(player_action+' '+str(campaign_state.get('current_scene',{}).get('current_decision_point','')))
    results=[]
    for e in world_bundle.get('memory_index',{}).get('entries',[]):
        sc=score_text(q,e.get('text','')+' '+' '.join(e.get('keywords',[])))+int(e.get('turn_number',0))//10
        if sc: results.append({'source':'memory_index','id':e.get('id'),'score':sc,'text':e.get('text','')})
    for bucket in ['npcs','locations','threads','events']:
        items=world_bundle.get(bucket,{}).get(bucket if bucket!='locations' else 'locations',{})
        for id_,obj in items.items():
            txt=json.dumps(obj,ensure_ascii=False); sc=score_text(q,txt)
            if id_ in player_action: sc+=100
            if sc: results.append({'source':bucket,'id':id_,'score':sc,'text':txt[:500]})
    results=sorted(results,key=lambda x:x['score'],reverse=True)[:limit]
    out=[]; total=0
    for r in results:
        if total+len(r['text'])>max_chars: break
        out.append(r); total+=len(r['text'])
    return out
def load_memory_index(path):
    if not os.path.exists(path): return {'index_version':'0.5','last_indexed_turn':0,'entries':[]}
    return json.load(open(path,encoding='utf-8'))
def save_memory_index(path,index):
    tmp=path+'.tmp'; open(tmp,'w',encoding='utf-8').write(json.dumps(index,ensure_ascii=False,indent=2)+'\\n'); os.replace(tmp,path)
def add_turn_memory(index, turn, text):
    kws=norm_words(text)[:20]; eid=f'turn_{turn:04d}'
    index.setdefault('entries',[]).append({'id':eid,'turn_number':turn,'type':'turn_summary','keywords':kws,'text':text})
    index['last_indexed_turn']=turn; index['entries']=index['entries'][-200:]
    return index
