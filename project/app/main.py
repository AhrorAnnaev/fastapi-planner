from contextlib import asynccontextmanager
from html import escape
from pathlib import Path
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from app.config import APP_NAME, DATABASE_URL
from app.database.store import create_store, MongoEventStore
from app.routes.events import router as events_router

TEMPLATES = Jinja2Templates(directory=str(Path(__file__).parent / 'templates'))

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.store = create_store()
    if isinstance(app.state.store, MongoEventStore):
        await app.state.store.connect()
    yield
    await app.state.store.close()

app = FastAPI(title=APP_NAME, version="1.0.0", lifespan=lifespan)
app.include_router(events_router, prefix="/api")

@app.get("/health")
async def health():
    mode = "memory" if DATABASE_URL == "memory://" else ("sqlite" if DATABASE_URL.startswith("sqlite") else "mongodb")
    return {"status": "ok", "database_mode": mode}

@app.get("/db-view", response_class=HTMLResponse)
async def database_view(request: Request):
    events = await request.app.state.store.list()
    rows = ''.join(f'<tr><td>{escape(str(item.get("id", "")))}</td><td>{escape(str(item.get("title", "")))}</td><td>{escape(str(item.get("location", "") or ""))}</td><td>{escape(str(item.get("description", "") or ""))}</td></tr>' for item in events)
    if not rows: rows = '<tr><td colspan="4">Документов пока нет</td></tr>'
    return HTMLResponse(f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Planner DB view</title><style>body{{font:15px system-ui;background:#f1f5f9;color:#111827;padding:32px}}main{{max-width:1200px;margin:auto;background:#fff;padding:24px;border-radius:14px}}table{{border-collapse:collapse;width:100%;margin-top:20px}}th,td{{border-bottom:1px solid #e2e8f0;padding:10px;text-align:left}}th{{background:#f8fafc}}a{{color:#2563eb}}</style><main><h1>Данные хранилища Planner</h1><p>Режим хранения: <b>{escape(DATABASE_URL.split(':',1)[0])}</b> · записей: {len(events)}</p><p><a href="/ui/events">Открыть интерфейс</a> · <a href="/docs">Swagger UI</a></p><table><thead><tr><th>ID</th><th>Название</th><th>Место</th><th>Описание</th></tr></thead><tbody>{rows}</tbody></table></main></html>''')

@app.get("/")
async def home():
    return RedirectResponse(url="/ui/events", status_code=303)

@app.get("/ui/events")
async def events_page(request: Request, message: str = ""):
    events = await request.app.state.store.list()
    return TEMPLATES.TemplateResponse(request=request, name="events.html", context={"title": APP_NAME, "events": events, "message": message})

@app.post("/ui/events")
async def create_event_from_form(request: Request, title: str = Form(...), location: str = Form(""), description: str = Form("")):
    from app.models.events import EventCreate
    payload = EventCreate(title=title, location=location, description=description)
    await request.app.state.store.create(payload.model_dump(exclude_none=True))
    return RedirectResponse(url="/ui/events?message=Событие+добавлено", status_code=303)

@app.get("/ui/events/{event_id}")
async def event_detail(request: Request, event_id: str):
    event = await request.app.state.store.get(event_id)
    if event is None: raise HTTPException(404, "Событие не найдено")
    return TEMPLATES.TemplateResponse(request=request, name="event_detail.html", context={"title": event['title'], "event": event})

@app.post("/ui/events/{event_id}/edit")
async def edit_event_from_form(request: Request, event_id: str, title: str = Form(...), location: str = Form(""), description: str = Form("")):
    event = await request.app.state.store.update(event_id, {"title": title, "location": location, "description": description})
    if event is None: raise HTTPException(404, "Событие не найдено")
    return RedirectResponse(url="/ui/events?message=Изменения+сохранены", status_code=303)

@app.post("/ui/events/{event_id}/delete")
async def delete_event_from_form(request: Request, event_id: str):
    if not await request.app.state.store.delete(event_id): raise HTTPException(404, "Событие не найдено")
    return RedirectResponse(url="/ui/events?message=Событие+удалено", status_code=303)
