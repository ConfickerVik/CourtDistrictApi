# GET /getListCourtByFias

Список судебных участков по `fias`-коду (напрямую через `sudrf.ru`).

## Запрос

```http
GET /getListCourtByFias?fias=<...>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `fias` | string | да | `fias_id` (UUID) |

## Пример

```bash
curl "http://localhost:5000/getListCourtByFias?fias=00000000-0000-0000-0000-000000000000"
```

## Ответ

```json
{
  "content": {
    "01": "Судебный участок № 1 ...",
    "02": "Судебный участок № 2 ...",
    "fias": "00000000-0000-0000-0000-000000000000"
  }
}
```

Если `fias` не передан, `get_court` вернул пусто или возникло исключение:

```json
{"content": null}
```

## Ограничения

- Внутри — один вызов `sudrf.ru/api.php?opt=court_list` (с ретраями до 20 попыток в `get_court`).
- `region` не принимается (в отличие от `/getListCourt`, где он хотя бы объявлен).
- Формат ответа идентичен `/getListCourt` и `/getListCourt2`.