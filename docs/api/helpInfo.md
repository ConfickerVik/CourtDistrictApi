# GET /helpInfo

Возвращает текст справки по использованию API.

## Запрос

```http
GET /helpInfo?locality=<dm|nodm>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `locality` | string | нет, default `nodm` | `nodm` — для пользователей без доступа к «дому» (`/helpInfo` без параметра); `dm` — расширенная справка |

## Пример

```bash
curl "http://localhost:5000/helpInfo"
curl "http://localhost:5000/helpInfo?locality=dm"
```

## Ответ

```json
{"content": "ОБЩИЕ правила для использования API:\n\t1) Файл должен быть формата csv..."}
```

Текст — многострочная строка, подробно описывающая:

- требования к CSV (`sep=';'`, UTF-8, колонки `cadastral_number`, `address`);
- значения `method_key` (`first`, `second`, `third`, `union`, `usa`);
- значения `type_entity` (`f`, `u`);
- рекомендации по выбору метода для физлиц и юрлиц;
- напоминание, что `region` обязателен для NER-методов и объединённых методов.

## Ограничения

- При `locality` не из `{"dm", "nodm"}` — `KeyError` → 500.
- Текст в `locality=dm` ссылается на «Параметр `entity`», в `locality=nodm` — на «Параметр `entity`» / «Параметр `type_entity`». В коде `main.py` параметр называется `type_entity`. См. [../faq.md](../faq.md).
- Пример запроса в `locality=nodm` содержит `example запроса` (латиницей) — это опечатка в тексте справки, не влияет на работу.