# GET /getListCourtByAddress

Список судебных участков по адресу через `fias.nalog.ru`.

## Запрос

```http
GET /getListCourtByAddress?address=<...>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `address` | string | да | Адрес |

## Пример

```bash
curl "http://localhost:5000/getListCourtByAddress?address=г.%20Иркутск,%20ул.%20Трилиссера,%20д.%2085"
```

## Ответ

```json
{
  "content": {
    "01": "Судебный участок № 1 ...",
    "fias": "00000000-0000-0000-0000-000000000000"
  }
}
```

`null` в `content`, если `GetAddressHint` не вернул `hints` или в иерархии нет дома.

## Ошибки

Нет `try/except` — при ошибке 500.

## Ограничения

- Использует **первую подсказку** `GetAddressHint` (в коде: «считаем, что это самое релевантное совпадение»).
- `addressType: 2` (муниципальное деление) в `GetAddressHint`, но `address_type=1` (административное) по умолчанию в `GetAddressItemById`. Это разные типы — стоит иметь в виду.
- См. также [getListCourt2.md](getListCourt2.md) — там та же логика, но по кадастровому номеру.