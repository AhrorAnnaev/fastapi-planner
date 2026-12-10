# Последовательность вызовов TaxiGo

## Заказ поездки
```mermaid
sequenceDiagram
  actor P as Пассажир
  participant UI as Клиент TaxiGo
  participant R as Ride Service
  participant D as Driver Service
  participant N as Notification Service
  P->>UI: Ввод адресов и тарифа
  UI->>R: POST /api/v1/rides + Idempotency-Key
  R->>R: Валидация и создание requested
  R->>D: Поиск доступного водителя
  D-->>R: driver_id / no-driver
  R->>N: RideRequested или DriverAssigned
  R-->>UI: ride_id, status
  UI-->>P: Подтверждение и статус
```

## Завершение и оплата
```mermaid
sequenceDiagram
  participant Driver
  participant Ride
  participant Payment
  participant Gateway as Платёжный шлюз
  Driver->>Ride: POST /rides/{id}/complete
  Ride->>Payment: RideCompleted(ride_id, amount)
  Payment->>Gateway: Инициировать оплату по token/reference
  Gateway-->>Payment: succeeded / declined
  Payment-->>Ride: PaymentSucceeded / PaymentFailed
```

Ни один шаг не предполагает передачу/хранение PAN/CVV. Для платежного провайдера используются токенизированные реквизиты или внешний идентификатор операции.
