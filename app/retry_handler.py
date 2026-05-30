from app.prompt_builder import build_repair_prompt
from app.schema_exporter import get_llm_response_json_schema, get_schema_for_prompt
from app.structured_response_parser import parse_llm_response
def retry_parse_if_needed(client,raw_response,error,max_retries):
    last=raw_response; err=error
    for _ in range(max_retries):
        last=client.generate(build_repair_prompt(last,err,get_schema_for_prompt()),get_llm_response_json_schema())
        ok,parsed,err2=parse_llm_response(last)
        if ok: return True,parsed,None,last,True
        err=err2 or 'Unknown validation error'
    return False,None,err,last,max_retries>0
