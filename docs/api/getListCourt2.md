# GET /getListCourt2

Список судебных участков по кадастровому номеру через `fias.nalog.ru` + `fias-public-service.nalog.ru`.

## Запрос

```http
GET /getListCourt2?cadastralNumber=<...>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `cadastralNumber` | string | да | Кадастровый номер |

## Пример

```bash
curl "http://localhost:5000/getListCourt2?cadastralNumber=00:00:000000:00000"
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

Если `object_id` не найден или `fias_house` отсутствует в иерархии — `{"content": null}`.

## Ошибки

В отличие от `/getListCourt`, здесь **нет `try/except`**. При ошибке внешнего API или парсинга ответ будет 500 (стандартная страница ошибки Flask).

## Ограничения

- Каждый вызов делает **три внешних запроса**: `GetObjectsByCadastralNumber` → `GetSpasSettings` (master-token) → `GetAddressItemById` → `sudrf.ru/api.php?opt=court_list`.
- Кэша нет, токен запрашивается на каждый вызов.