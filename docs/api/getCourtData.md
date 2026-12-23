# POST /getCourtData

Основной эндпоинт: принимает CSV-файл и определяет судебный участок для каждой строки.

## Запрос

```http
POST /getCourtData?method_key=<...>&type_entity=<...>&region=<...>&fantom=<...>
Content-Type: multipart/form-data
```

| Параметр | Где | Тип | Обязательность | Описание |
|---|---|---|---|---|
| `method_key` | query | string | да | `first`, `second`, `third`, `union`, `usa` |
| `type_entity` | query | string | да | `f` (физлицо) или `u` (юрлицо) |
| `region` | query | int | для `second` / `union` / `usa` | Код региона (например, `38` для Иркутской области) |
| `fantom` | query | string | нет, default `root` | Имя пользователя Cuba; используется как имя файла `temp_results/<fantom>.json` |
| `file` | body | file | да | CSV, `sep=';'`, UTF-8, колонки `cadastral_number`, `address` |

Доступные комбинации `(type_entity, method_key)`:

| `method_key` | `type_entity=f` | `type_entity=u` |
|---|---|---|
| `first` | ✅ | ❌ (вернёт `{"content": null}`) |
| `second` | ✅ | ✅ |
| `third` | ✅ | ✅ |
| `union` | ✅ | ❌ |
| `usa` | ✅ | ✅ |

## Пример

```bash
curl -X POST "http://localhost:5000/getCourtData?method_key=second&type_entity=f&region=38&fantom=ivan" \
  -F "file=@objects.csv"
```

`objects.csv`:

```csv
cadastral_number;address
00:00:000000:00000;г. Иркутск, ул. Трилиссера, д. 85, кв. 112
00:00:000000:00001;г. Иркутск, ул. Рабоче-Крестьянская, д.45, 86
```

## Ответ

```json
{
  "court": [
    {
      "cadastral_number": "00:00:000000:00000",
      "address": "г. Иркутск, ул. Трилиссера, д. 85",
      "OBJECTGUID": "00000000-0000-0000-0000-000000000000",
      "court_name": "Судебный участок № 1 ...",
      "method": "Определение ГАР ID и ФИАС, выгрузка по АПИ",
      "id": 0,
      "type_entity": "физ.лицо"
    }
  ],
  "stats": {
    "undef": "0",
    "court_district": "1",
    "court": "0",
    "percent": "100.0"
  }
}
```

Состав полей объекта в `court` **зависит от `method_key`**:

- `first` / `union` (для физлиц) — исходные колонки + `court_name`, `OBJECTGUID`, `method`;
- `second` / `usa` — исходные колонки + `id`, `OBJECTGUID`, `court_name`, `method`;
- `third` — исходные колонки + `lk_address_api`, `lk_clear_address`, `OBJECTGUID`, `court_name`, `method`.

Общими остаются `cadastral_number`, `address`, `court_name`, `method`. Поле `type_entity` добавляется в конце: `"физ.лицо"` или `"юр.лицо"`.

Поле `stats` содержит строковые значения (см. `core/utils.py::stats`):

| Ключ | Что означает |
|---|---|
| `undef` | число строк, где `court_name` не матчит `суд$` / `\sсуд\s` / `Судебный участок` |
| `court_district` | число строк с `Судебный участок` в `court_name` |
| `court` | число строк с `суд$` (вторая группа `(\sсуд\s)` в `stats` не учитывается) |
| `percent` | `court_district / (len(df) / 100)` |

## Побочные эффекты

- Пишет `temp_results/<fantom>.json` (перезаписывает файл, если он уже есть).
- Пишет весь ответ в лог (`logger.info(response)`).

## Ограничения

- При `type_entity=u` доступны только `second`, `third`, `usa`.
- Для `second`, `union`, `usa` параметр `region` **нужен явно** — иначе `method_two` попытается взять его из первой строки `cadastral_number.split(':')[0]`, и при ошибке вернёт пустой DataFrame.
- Проверка наличия `":"` в `cadastral_number` (в `method_one` и `union_work_fiz`) смотрит **только первую строку** (`data.iloc[0, 0]`). Если в первой строке `:` нет, вернётся пустой результат, даже если в остальных строках `:` есть.
- Гонка при параллельных запросах с одинаковым `fantom`: файл перезаписывается.
- См. также [../faq.md](../faq.md).