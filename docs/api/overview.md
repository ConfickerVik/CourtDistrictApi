# Общие соглашения API

Базовый URL в примерах — `http://localhost:5000` (см. `settings.host_flask` / `settings.port_flask`).

## Форматы ответов

У сервиса два несовместимых формата ответа:

1. **`POST /getCourtData`** возвращает:
   ```json
   {"court": [...], "stats": {...}}
   ```

2. **Все остальные эндпоинты** возвращают:
   ```json
   {"content": ...}
   ```

Если данные не найдены или возникла ошибка — как правило, возвращается `{"content": null}` **с HTTP-кодом 200**. Исключения — `/getListCourt2` и `/getListCourtByAddress`: они возвращают 500 при ошибке (в них нет `try/except`).

## Формат входа для `POST /getCourtData`

- `multipart/form-data`, файл — в поле `file`.
- CSV с разделителем `;`, кодировка UTF-8, колонки `cadastral_number` и `address`.
- Подробнее — [guides/csv-format.md](../guides/csv-format.md).

## Параметры

Полный справочник — [guides/params.md](../guides/params.md).

## Внешние вызовы

Каждый запрос к `POST /getCourtData` синхронно дергает внешние API (ГАР / NER / sudrf / ФИАС nalog.ru) на каждую строку (кроме случаев, где используется `parallel_apply`). Кэширования нет. Подробнее об ограничениях производительности — [faq.md](../faq.md).

## Ошибки

| Ситуация | Код | Тело |
|---|---|---|
| `type_entity`/`method_key` не из словаря | 200 | `{"content": null}` (для `/getCourtData`) |
| `file` не передан | 200 | `{"content": null}` |
| Исключение в обработчике `/getCourtData` | 200 | `{"content": null}` |
| Исключение в `/getListCourt2` или `/getListCourtByAddress` | 500 | Flask error page |
| Неизвестный `locality` в `/helpInfo` | 500 | `KeyError` |
| Ошибка внешнего API | 200 | `null` в поле `content` либо `"Неопределено"` в поле `court_name` |

Валидации входных параметров нет — это задокументированное поведение, а не баг.

## Кодировка

Принимаемый CSV — строго UTF-8. Ответ NER API (`dm-irk.smartdata.dev`) декодируется как `windows-1251` (`ner_query.content.decode("windows-1251")`).