import json
from typing import Any
from pydantic import ValidationError
from app.response_models import LLMGameResponse
def parse_llm_response(raw_response:str|dict[str,Any]):
    if raw_response is None: return False,None,'Empty response'
    try: data=json.loads(raw_response) if isinstance(raw_response,str) else raw_response
    except json.JSONDecodeError as e: return False,None,f'Invalid JSON: {e}'
    if not isinstance(data,dict): return False,None,'Response must be JSON object'
    try: return True,LLMGameResponse.model_validate(data),None
    except ValidationError as e: return False,None,str(e)
def response_to_patch(resp:LLMGameResponse): return resp.model_dump(mode='json')
