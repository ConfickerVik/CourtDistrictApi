# GET /getCourtByCadastral

Поиск судебного участка по одному кадастровому номеру через справочник ГАР.

## Запрос

```http
GET /getCourtByCadastral?cadastral=<...>
```

| Параметр | Тип | Обязательность | Описание |
|---|---|---|---|
| `cadastral` | string | да | Кадастровый номер, например `00:00:000000:00000` |

## Пример

```bash
curl "http://localhost:5000/getCourtByCadastral?cadastral=00:00:000000:00000"
```

## Ответ

```json
{
  "cadastral_number": "00:00:000000:00000",
  "address": null,
  "OBJECTGUID": "00000000-0000-0000-0000-000000000000",
  "court_name": "Судебный участок № 1 ...",
  "method": "Поиск по одному кадастру"
}
```

- `cadastral_number` — из запроса.
- `OBJECTGUID` — `fias` из `handler_for_method_one` (`data.iloc[1]`).
- `court_name` — `court` из `handler_for_method_one` (`data.iloc[0]`).
- `address` — всегда `null`.
- `method` — фиксированная строка `"Поиск по одному кадастру"`.

## Ошибки

- Если `handler_for_method_one` вернул `'Неопределено'` — все поля `null`, `method` заполнен.
- Исключение → 200 и JSON со всеми `null`-полями.

## Ограничения

- Внутри вызываются три внешних API: ГАР → `OBJECTGUID` → `sudrf.ru`. См. [../architecture.md](../architecture.md).
- Если `OBJECTGUID` не найден ни на одном шаге — `court_name = "Неопределено"` превращается в `null` в ответе (из-за проверки `if data.iloc[0] != 'Неопределено'`).