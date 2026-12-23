# Параметры запросов

Сводная таблица параметров, используемых в эндпоинтах. Подробности — на страницах конкретных эндпоинтов в разделе [api/](../api/overview.md).

## `method_key` — метод поиска

Используется только в [POST /getCourtData](../api/getCourtData.md).

| Значение | Что делает | `type_entity=f` | `type_entity=u` |
|---|---|---|---|
| `first` | Поиск по справочнику ГАР по кадастровому номеру → `sudrf.ru` | ✅ | ❌ |
| `second` | Поиск через модель NER по адресу | ✅ | ✅ |
| `third` | Поиск по адресу через `sudrf.ru` | ✅ | ✅ |
| `union` | Последовательно `first` → `second` → `third` для физлиц | ✅ | ❌ |
| `usa` | Последовательно `second` → `third` (для физ/юр) | ✅ | ✅ |

Комбинации `(type_entity=u, method_key=first)` и `(type_entity=u, method_key=union)` отсутствуют в `dictionary` в `main.py` → вернётся `{"content": null}`.

## `type_entity` — тип лица

| Значение | В ответе (`type_entity`) |
|---|---|
| `f` | `"физ.лицо"` |
| `u` | `"юр.лицо"` |

## `region` — код региона

Числовой код субъекта РФ (`38` — Иркутская область, `33` — Владимирская, и т.д.).

- **Обязателен** для `second`, `union`, `usa` (согласно README и `helpInfo`).
- В коде `method_two` при `region=None` пытается взять его из `cadastral_number.split(':')[0]` первой строки; при ошибке возвращает пустой `DataFrame`. Так что технически для `second` можно не передавать, если первая строка содержит `:` и первый сегмент — число, но полагаться на это не стоит.
- В `/getCourtData` при `type_entity=f&method_key=first` или `third` — не используется.
- В `/getListCourt` объявлен, но игнорируется.

## `fantom` — имя пользователя Cuba

- Используется как имя файла: `temp_results/<fantom>.json`.
- Default: `root`.
- Не нормализуется (`Ivan` ≠ `ivan`).
- Участвует в `/getCourtData`, `/getLastQueryCourt`, `/deleteLastQueryCourt`.

## `address_type` — тип деления в ГАР

Используется в `/getGarInfoByCadastral` и `/getGarInfoByAddress`.

| Значение | Смысл |
|---|---|
| `1` (default) | Административное деление |
| `2` | Муниципальное деление |

## `locality` — вариант справки в `/helpInfo`

| Значение | Кому |
|---|---|
| `nodm` (default) | Без доступа к «дому» — краткая справка |
| `dm` | Расширенная справка |

## Имена параметров для одиночных эндпоинтов

| Эндпоинт | Параметр |
|---|---|
| `/getCourtByAddress` | `address` |
| `/getCourtByCadastral` | `cadastral` |
| `/getListCourt` | `address` (+ `region`, игнорируется) |
| `/getListCourt2` | `cadastralNumber` |
| `/getListCourtByAddress` | `address` |
| `/getListCourtByFias` | `fias` |
| `/getGarInfoByCadastral` | `cadastralNumber`, `address_type` |
| `/getGarInfoByAddress` | `address`, `address_type` |

Обрати внимание на разнобой: `cadastral` vs `cadastralNumber`, `fias` vs `fantom`, `type_entity` vs `entity` в тексте `helpInfo`. Используй именно те имена, что указаны в таблице выше — они соответствуют коду.