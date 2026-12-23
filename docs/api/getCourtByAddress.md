# GET /getCourtByAddress

Поиск судебного участка по одному адресу через `sudrf.ru`.

## Запрос

```http
GET /getCourtByAddress?address=<...>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `address` | string | да | Адрес, например `г. Иркутск, ул. Трилиссера, д. 85` |

## Пример

```bash
curl "http://localhost:5000/getCourtByAddress?address=г.%20Иркутск,%20ул.%20Трилиссера,%20д.%2085"
```

## Ответ

```json
{
  "cadastral_number": null,
  "address": "г. Иркутск, ул. Трилиссера, д. 85",
  "OBJECTGUID": "00000000-0000-0000-0000-000000000000",
  "court_name": "Судебный участок № 1 ...",
  "method": "Поиск по одному адресу"
}
```

- `address` — нормализованный адрес от `sudrf.ru` (первая подсказка), а **не** исходный.
- `OBJECTGUID` — `fias_id` первой подсказки.
- `court_name` — `ZNACHATR` первого суда из `get_court(fias_id)`.
- `cadastral_number` — всегда `null`.
- `method` — фиксированная строка `"Поиск по одному адресу"`.

## Ошибки

Все ошибки (`clear_address` вернул `None`, `request_sudrf` вернул `None`, пустой список подсказок, исключение) возвращают 200 и JSON со всеми `null`-полями (но с заполненным `method`).

## Ограничения

- Внутри вызывается `sudrf.ru` (подсказки + `get_court`), с ретраями до 20 попыток в `get_court` / `request_sudrf`.
- `verify=False` в глобальном `httpx.Client` — TLS-сертификаты не проверяются.