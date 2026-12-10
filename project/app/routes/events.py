from fastapi import APIRouter, HTTPException, Request, status
from app.models.events import EventCreate, EventUpdate

router = APIRouter(prefix="/events", tags=["events"])

@router.get("")
async def list_events(request: Request):
    return await request.app.state.store.list()

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_event(payload: EventCreate, request: Request):
    return await request.app.state.store.create(payload.model_dump(exclude_none=True))

@router.get("/{event_id}")
async def get_event(event_id: str, request: Request):
    item = await request.app.state.store.get(event_id)
    if item is None: raise HTTPException(404, "Событие не найдено")
    return item

@router.patch("/{event_id}")
async def update_event(event_id: str, payload: EventUpdate, request: Request):
    item = await request.app.state.store.update(event_id, payload.model_dump(exclude_unset=True))
    if item is None: raise HTTPException(404, "Событие не найдено")
    return item

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(event_id: str, request: Request):
    deleted = await request.app.state.store.delete(event_id)
    if not deleted: raise HTTPException(404, "Событие не найдено")
    return None
