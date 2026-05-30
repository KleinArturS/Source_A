from abc import ABC, abstractmethod
from app.config import AppConfig
class LLMClient(ABC):
    mode='base'
    @abstractmethod
    def generate(self,prompt:str,schema:dict|None=None)->str|dict: ...
class MockLLMClient(LLMClient):
    mode='mock'
    def __init__(self,invalid_json=False): self.invalid_json=invalid_json
    def generate(self,prompt,schema=None):
        if self.invalid_json: return '{"narration":"broken","thread_updates":"not a list"'
        return {'narration':'Ветер шевелит траву у края леса. Где-то впереди поднимается тонкая полоска дыма, а между деревьями виднеется неясная тропа.','scene_update':{'time_of_day':'late afternoon','environment':'forest edge with distant smoke and a narrow trail','immediate_situation':'The player character notices signs of habitation nearby.','current_decision_point':'Follow the trail, observe from the trees, or move away from the smoke.','active_npc_ids':[]},'player_update':{'known_facts_add':['There is likely habitation near the forest.']},'world_updates':{'unknowns_add':['It is unknown whether anyone witnessed the arrival.']},'location_updates':[{'create_if_missing':True,'name':'Unknown forest edge','known_to_player':True,'description':'A quiet forest edge with a narrow trail and distant smoke.','region':'unknown','tags_add':['forest','wilderness']}],'thread_updates':[{'create_if_missing':True,'title':'Find the source of the smoke','description':'The player character noticed distant smoke that may indicate habitation.','status':'open','urgency':'medium','known_to_player':True,'consequences_if_ignored':'The opportunity for early contact may pass.'}],'state_changes_summary':'The world now tracks a forest-edge location and an open thread about distant smoke.'}
class OpenAILLMClient(LLMClient):
    mode='openai'
    def __init__(self,api_key,model,use_structured_outputs=True):
        from openai import OpenAI
        self.client=OpenAI(api_key=api_key); self.model=model
    def generate(self,prompt,schema=None):
        r=self.client.chat.completions.create(model=self.model,messages=[{'role':'user','content':prompt}],temperature=0.8,response_format={'type':'json_object'})
        return r.choices[0].message.content or ''
def create_llm_client(config:AppConfig):
    if config.llm_provider=='openai' and not config.openai_api_key: print('Warning: LLM_PROVIDER=openai but no key; using mock.')
    return OpenAILLMClient(config.openai_api_key,config.openai_model,config.llm_use_structured_outputs) if config.effective_provider=='openai' else MockLLMClient(config.mock_invalid_json)
