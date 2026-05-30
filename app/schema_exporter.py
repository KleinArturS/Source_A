import json
from pathlib import Path
from app.response_models import LLMGameResponse
def get_llm_response_json_schema(): return LLMGameResponse.model_json_schema()
def save_schema_to_file(path='data/llm_response_schema.json'):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(get_llm_response_json_schema(),ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); return p
def get_schema_for_prompt(): return json.dumps(get_llm_response_json_schema(),ensure_ascii=False,separators=(',',':'))
