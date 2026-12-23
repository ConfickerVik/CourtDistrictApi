# GET /getGarInfoByCadastral

Полная информация по объекту ГАР из `fias-public-service.nalog.ru` по кадастровому номеру.

## Запрос

```http
GET /getGarInfoByCadastral?cadastralNumber=<...>&address_type=<1|2>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `cadastralNumber` | string | да | Кадастровый номер |
| `address_type` | int | нет, default `1` | `1` — административное деление, `2` — муниципальное |

## Пример

```bash
curl "http://localhost:5000/getGarInfoByCadastral?cadastralNumber=00:00:000000:00000&address_type=1"
```

## Ответ

Сырой JSON от `fias-public-service.nalog.ru/api/spas/v2.0/GetAddressItemById`:

```json
{
  "content": {
    "addresses": [
      {
        "hierarchy": [
          { "object_type": "region", "object_guid": "..." },
          { "object_type": "house",  "object_guid": "..." }
        ]
      }
    ]
  }
}
```

Точный состав полей зависит от внешнего API; сервис возвращает его без изменений.

Если `object_id` не найден, нет master-token или `GetAddressItemById` вернул не-200:

```json
{"content": null}
```

## Ограничения

- `master-token` запрашивается **на каждый вызов** (`get_master_token_fias_nalog_ru`).
- Внешний API может быть недоступен — сервис вернёт `{"content": null}` без деталей.
- См. также [getGarInfoByAddress.md](getGarInfoByAddress.md).