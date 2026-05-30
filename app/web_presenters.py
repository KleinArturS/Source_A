def compact_status(snapshot: dict) -> dict:
    c=snapshot.get('campaign_state',{})
    return {'turn_number': c.get('turn_number'), 'campaign_title': c.get('campaign_title'), 'llm_provider': snapshot.get('llm_provider'), **(snapshot.get('last_llm_response_status') or {})}
