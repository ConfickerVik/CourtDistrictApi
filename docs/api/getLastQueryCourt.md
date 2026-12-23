# GET /getLastQueryCourt

Возвращает последний сохранённый результат запроса `POST /getCourtData` для указанного `fantom`.

## Запрос

```http
GET /getLastQueryCourt?fantom=<...>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `fantom` | string | да (фактически) | Имя пользователя Cuba. Используется как имя файла `temp_results/<fantom>.json` |

Если `fantom` не передан, `fantom + ".json"` выбросит `TypeError` (`None + str`), и сервер вернёт 500.

## Пример

```bash
curl "http://localhost:5000/getLastQueryCourt?fantom=ivan"
```

## Ответ

Успех — сохранённый JSON (тот же формат, что и у `/getCourtData`):

```json
{
  "court": [ ... ],
  "stats": { ... }
}
```

Файла нет — `{"content": null}` (HTTP 200).

## Ограничения

- Работает **с файлом** `temp_results/<fantom>.json`, а не с Redis. Название эндпоинта и README («получение результата по ключу в Redis») вводят в заблуждение — см. [../faq.md](../faq.md).
- `fantom` не нормализуется: `Ivan` и `ivan` — разные файлы.