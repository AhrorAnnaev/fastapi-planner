from contextlib import asynccontextmanager
from datetime import datetime, timezone
from html import escape
from bson import ObjectId
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import HTMLResponse
from app.database import connect_database, close_database
from app.models import Ride, RideCreate, RideStatus, RideStatusUpdate

ALLOWED = {
    RideStatus.requested: {RideStatus.accepted, RideStatus.cancelled},
    RideStatus.accepted: {RideStatus.arrived, RideStatus.cancelled},
    RideStatus.arrived: {RideStatus.in_progress, RideStatus.cancelled},
    RideStatus.in_progress: {RideStatus.completed, RideStatus.cancelled},
    RideStatus.completed: {RideStatus.payment_failed},
    RideStatus.cancelled: set(),
    RideStatus.payment_failed: set(),
}

def serialize(ride: Ride):
    data = ride.model_dump(mode='json')
    data['id'] = str(ride.id)
    data.pop('_id', None)
    return data

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_database()
    yield
    await close_database()

app = FastAPI(title='TaxiGo Ride Service', version='1.0.0', lifespan=lifespan)

@app.get('/health')
async def health(): return {'status':'ok','service':'ride'}

@app.get('/db-view', response_class=HTMLResponse)
async def database_view():
    rides = await Ride.find_all().sort('-created_at').to_list()
    rows = ''.join(
        '<tr>'
        f'<td>{escape(str(item.id))}</td>'
        f'<td>{escape(item.passenger_id)}</td>'
        f'<td>{escape(item.pickup.label)}</td>'
        f'<td>{escape(item.destination.label)}</td>'
        f'<td>{escape(item.status.value)}</td>'
        f'<td>{escape(item.tariff.code)} · {item.tariff.price:.2f} {escape(item.tariff.currency)}</td>'
        f'<td>{escape(item.created_at.isoformat())}</td>'
        '</tr>' for item in rides
    ) or '<tr><td colspan="7">Документов пока нет</td></tr>'
    return HTMLResponse(f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MongoDB — TaxiGo</title><style>body{{font:15px system-ui;background:#f1f5f9;color:#0f172a;margin:32px}}main{{max-width:1400px;margin:auto;background:white;padding:24px;border-radius:14px;box-shadow:0 8px 30px #0f172a12}}h1{{margin-top:0}}.tag{{display:inline-block;background:#dbeafe;padding:5px 10px;border-radius:20px}}table{{width:100%;border-collapse:collapse;margin-top:20px}}th,td{{padding:10px;text-align:left;border-bottom:1px solid #e2e8f0}}th{{background:#f8fafc}}code{{overflow-wrap:anywhere}}a{{color:#2563eb}}</style><main><h1>MongoDB · коллекция rides</h1><p>Ride Service · фактические документы из подключённой базы <span class="tag">taxigo_rides</span></p><p><a href="/docs">Открыть Swagger UI</a></p><table><thead><tr><th>ObjectId</th><th>Passenger</th><th>Откуда</th><th>Куда</th><th>Статус</th><th>Тариф</th><th>Создано</th></tr></thead><tbody>{rows}</tbody></table><p>Показано документов: {len(rides)}</p></main></html>''')

@app.post('/api/v1/rides', status_code=201)
async def create_ride(payload: RideCreate, idempotency_key: str | None = Header(default=None, alias='Idempotency-Key')):
    key = idempotency_key or payload.idempotency_key
    existing = await Ride.find_one(Ride.idempotency_key == key)
    if existing: return serialize(existing)
    ride = Ride(**payload.model_dump(exclude={'idempotency_key'}), idempotency_key=key)
    ride.status_history = [{'status': RideStatus.requested.value, 'at': datetime.now(timezone.utc).isoformat()}]
    await ride.insert()
    return serialize(ride)

@app.get('/api/v1/rides')
async def list_rides(passenger_id: str):
    rows = await Ride.find(Ride.passenger_id == passenger_id).sort('-created_at').to_list()
    return [serialize(row) for row in rows]

@app.get('/api/v1/rides/{ride_id}')
async def get_ride(ride_id: str):
    if not ObjectId.is_valid(ride_id): raise HTTPException(404, 'Поездка не найдена')
    ride = await Ride.get(ObjectId(ride_id))
    if ride is None: raise HTTPException(404, 'Поездка не найдена')
    return serialize(ride)

@app.patch('/api/v1/rides/{ride_id}/status')
async def update_status(ride_id: str, payload: RideStatusUpdate):
    if not ObjectId.is_valid(ride_id): raise HTTPException(404, 'Поездка не найдена')
    ride = await Ride.get(ObjectId(ride_id))
    if ride is None: raise HTTPException(404, 'Поездка не найдена')
    if payload.status not in ALLOWED[ride.status]:
        raise HTTPException(409, f'Недопустимый переход {ride.status.value} -> {payload.status.value}')
    ride.status = payload.status
    ride.updated_at = datetime.now(timezone.utc)
    ride.status_history.append({'status': payload.status.value, 'at': ride.updated_at.isoformat()})
    await ride.save()
    return serialize(ride)
