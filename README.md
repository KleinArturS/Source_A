# AI Text RPG MVP 0.5 — Full Build

Это исправленная полная сборка 0.5: она является продолжением 0.4, а не сокращённым прототипом. Внутри сохранены core-модули narrative engine: world state, structured responses, entity linking, rolling summary, memory index, retrieval, audit log, console loop и добавлен web layer.

## Console
```bash
python main.py
python main.py --self-test
```

## Web
```bash
pip install -r requirements.txt
python main_web.py
```
Open http://127.0.0.1:8000

Alternative:
```bash
uvicorn app.web_api:app --reload
```

## API
- GET /api/snapshot
- POST /api/action
- POST /api/command
- GET /api/log/recent?limit=10
- GET /api/audit/recent?limit=10
- POST /api/reset with {"confirm":"RESET"}

No React, no DB, no auth, no cloud, no embeddings.
