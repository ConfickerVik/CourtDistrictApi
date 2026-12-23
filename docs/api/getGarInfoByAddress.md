# GET /getGarInfoByAddress

Полная информация по объекту ГАР из `fias-public-service.nalog.ru` по адресу.

## Запрос

```http
GET /getGarInfoByAddress?address=<...>&address_type=<1|2>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `address` | string | да | Адрес |
| `address_type` | int | нет, default `1` | `1` — административное, `2` — муниципальное |

## Пример

```bash
curl "http://localhost:5000/getGarInfoByAddress?address=г.%20Иркутск,%20ул.%20Трилиссера,%20д.%2085&address_type=1"
```

## Ответ

Сырой JSON от `GetAddressItemById` (см. [getGarInfoByCadastral.md](getGarInfoByCadastral.md)):

```json
{
  "content": {
    "addresses": [
      {
        "hierarchy": [ ... ]
      }
    ]
  }
}
```

Если `GetAddressHint` не вернул `hints` или `GetAddressItemById` вернул не-200:

```json
{"content": null}
```

## Ограничения

- `GetAddressHint` вызывается с `addressType: 2` (муниципальное), а `GetAddressItemById` — с `address_type` из запроса. Это разные значения; если нужен консистентный результат — передавай `address_type=2` явно.
- `master-token` запрашивается на каждый вызов.
- `address` не очищается через `clear_address` — в `fias-public-service` уходит ровно то, что пришло в query.