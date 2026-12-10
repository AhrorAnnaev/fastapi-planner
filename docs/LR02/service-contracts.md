# TaxiGo — структура микросервисов и API (ЛР №2)

## Вариант файловой структуры
```text
taxigo/
  services/ride_service/app/{main.py,config.py,database.py,models.py,routes.py}
  services/driver_service/app/{main.py,models.py,routes.py}
  services/payment_service/app/{main.py,models.py,routes.py}
  shared/{errors.py,trace.py}
  docker-compose.yml
  .env.example
```

Сервисы изолируют бизнес-области. В учебном комплекте наиболее полно раскрыт Ride-сервис; Driver и Payment задаются контрактами и могут развиваться независимо. Коммуникация на первом этапе — HTTP/JSON, позднее — события через брокер.

## Контракты

### Ride service
- `POST /api/v1/rides` — создать поездку. Вход: `passenger_id`, `pickup`, `destination`, `tariff_code`, `Idempotency-Key`. Ответ: `ride_id`, `status`, `created_at`.
- `GET /api/v1/rides/{ride_id}` — получить состояние.
- `GET /api/v1/rides?passenger_id=...` — история пассажира.
- `PATCH /api/v1/rides/{ride_id}/status` — переход состояния только по разрешенной машине состояний.
- `POST /api/v1/rides/{ride_id}/locations` — входящая GPS-точка (в полном варианте — Location service).

### Driver service
- `PATCH /api/v1/drivers/{driver_id}/availability` — смена доступности.
- `POST /api/v1/drivers/{driver_id}/accept/{ride_id}` — принять запрос; конфликт при повторном назначении.

### Payment service
- `POST /api/v1/payments` — инициировать платёж по `ride_id` и `amount`.
- `GET /api/v1/payments/{payment_id}` — статус операции.

## Статусы поездки
`requested → accepted → arrived → in_progress → completed`. Альтернативные конечные статусы: `cancelled`, `payment_failed`. Недопустимый переход отвергается кодом 409.

## Данные и надёжность
Документы принадлежат сервису-владельцу. Snapshot тарифа фиксируется в заказе, чтобы стоимость не менялась задним числом. Платёжные реквизиты в TaxiGo не сохраняются: сервис хранит только идентификатор операции провайдера, сумму и результат. Для распределенных процессов применяется компенсирующая логика, а не попытка транзакции между базами.
