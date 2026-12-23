# GET /deleteLastQueryCourt

Удаляет сохранённый результат `POST /getCourtData` для указанного `fantom`.

## Запрос

```http
GET /deleteLastQueryCourt?fantom=<...>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `fantom` | string | да (фактически) | Имя пользователя Cuba |

## Пример

```bash
curl "http://localhost:5000/deleteLastQueryCourt?fantom=ivan"
```

## Ответ

```json
{"successful": true}
```

Если файла нет:

```json
{"successful": false}
```

## Ограничения

- Работает с файлом `temp_results/<fantom>.json`; Redis не задействован.
- Если `fantom` не передан — `TypeError` → 500.