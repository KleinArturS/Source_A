from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.game_service import GameService
from app.web_models import ActionRequest, CommandRequest, ResetRequest
app=FastAPI(title='AI Text RPG MVP 0.5 Full')
ROOT=Path(__file__).resolve().parents[1]; WEB=ROOT/'web'; service=GameService()
app.mount('/static', StaticFiles(directory=str(WEB)), name='static')
@app.get('/')
def index(): return FileResponse(WEB/'index.html')
@app.get('/api/snapshot')
def snapshot(): return service.snapshot()
@app.post('/api/action')
def action(req:ActionRequest): return service.process_player_action(req.action)
@app.post('/api/command')
def command(req:CommandRequest): return service.run_console_command(req.command)
@app.get('/api/log/recent')
def recent_log(limit:int=Query(10,ge=1,le=100)): return service.manager.read_recent_log(limit)
@app.get('/api/audit/recent')
def recent_audit(limit:int=Query(10,ge=1,le=100)):
    from app.audit_log import read_recent_audit
    return read_recent_audit(service.config.audit_log_path,limit)
@app.post('/api/reset')
def reset(req:ResetRequest): return service.reset(req.confirm)
