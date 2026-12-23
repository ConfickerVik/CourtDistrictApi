# FAQ и ограничения

## Почему результат не в Redis, хотя README про Redis?

`main.py` создаёт `redis_client = RedisConsumer(...)` и импортирует `RedisConsumer`, но **нигде не вызывает** `save_result()` или `get_result()`. Фактически результат `POST /getCourtData` сохраняется в файл `temp_results/<fantom>.json` (по умолчанию `temp_results/root.json`), и `/getLastQueryCourt` / `/deleteLastQueryCourt` тоже работают с файлом.

Фраза из README «`fantom` принимает имя пользователя Cuba для получения результата по ключу в Redis» не соответствует текущему коду. См. [api/getLastQueryCourt.md](api/getLastQueryCourt.md) и [architecture.md](architecture.md).

## Redis уже развёрнут на проде. А локально?

Для локального запуска без Redis можно закомментировать строку в `main.py`:

```python
# redis_client = RedisConsumer(host=settings.host_redis, port=settings.port_redis)
```

Импорт `from redis_consumer.consumer import RedisConsumer` тоже можно закомментировать (или оставить — модуль импортируется без подключения, `redis.Redis(...)` не открывает соединение при создании). Если Redis локально не поднят, закомментируй создание клиента, чтобы не отвлекаться на установку/запуск Redis.

## Почему `region` обязателен для NER?

`method_two` вызывает `ner_api(data, region_code=region)`, а `ner_api` строит URL `dm-irk.smartdata.dev/ner-api/search_fias_ner/{region}`. Без региона NER-запрос некуда отправить. В `method_two` есть fallback — взять регион из `cadastral_number.split(':')[0]` первой строки, но он срабатывает только если первая строка содержит `:` и первый сегмент — целое число. Поэтому для `second`, `union`, `usa` передавай `region` явно.

## Почему `type_entity=u&method_key=first` возвращает `{"content": null}`?

В `main.py` словарь `dictionary` содержит:

```python
"u": {
    "second": method_two,
    "third": method_three,
    "usa": union_search_by_address,
}
```

Ключей `first` и `union` для `u` нет. `dictionary.get("u").get("first")` вернёт `None`, дальше `get_handler(data)` выбросит `AttributeError`, и `except` вернёт `{"content": null}` (HTTP 200).

## Почему `/getListCourt2` и `/getListCourtByAddress` возвращают 500?

В `main.py` у этих двух эндпоинтов **нет `try/except`**:

```python
@app.route("/getListCourt2", methods=["GET"])
def get_list_court_by_fias():
    response = {"content": None}
    cadastral_number = request.args.get("cadastralNumber")
    response["content"] = search_court_list(cadastral_number)
    return jsonify(response)
```

При любой ошибке внутри `search_court_list` / `search_court_list_by_address` Flask вернёт 500. В остальных эндпоинтах ошибки ловятся и возвращается `{"content": null}` с кодом 200.

## Почему `region` в `/getListCourt` игнорируется?

В коде:

```python
for elem in courts:
    # if region == elem["VNKOD"][:2]:
    temp[elem["VNKOD"][2:4]] = elem["ZNACHATR"]
```

Строка закомментирована. `region` принимается, но не фильтрует.

## Почему `/helpInfo` возвращает 500?

`data_help[locality]` при `locality` не из `{"dm", "nodm"}` выбросит `KeyError`. Параметр `locality` не валидируется.

## Что за «кракозябры»?

- `README.md` и остальные файлы в репозитории — нормальный UTF-8.
- `snapshot.txt` — UTF-8 с «кракозябрами» (текст был сохранён как cp1251 после UTF-8). По содержимому это дубль `README.md` + `requirements.txt`.
- `structure.txt` — UTF-8 с BOM. MkDocs такое читает нормально, но при желании можно пересохранить без BOM.

## Что за склейки в `exclude` в `clear_address`?

В `core/utils.py` две пары соседних строк записаны без запятых:

```python
r'квартал\sзастройки'
r'район\sКурортного\sгородка',
# и
r'квартал\sзастройки'
r'номер\sна\sэтаже\s'
```

Python склеивает их в один строковый литерал, из-за чего эти шаблоны не работают как задумано. Подробнее — [guides/address-cleaning.md](guides/address-cleaning.md).

## Почему `method_one` и `union_work_fiz` проверяют `":"` только в первой строке?

В коде:

```python
if ":" in data.iloc[0, 0]:
    ...
```

`data.iloc[0, 0]` — первая ячейка первой строки. Если в первой строке `:` нет, метод вернёт пустой `DataFrame` (или `{"content": null}` на уровне API), даже если в остальных строках кадастровые номера с `:`.

## Как локально запустить?

```bash
git clone <repo>
cd <repo>
python3 -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\activate.bat
pip install -r requirements.txt
```

Создай `settings.py` (он в `structure.txt`, но в присланном снимке его нет) с полями `host_flask`, `port_flask`, `host_redis`, `port_redis`. Если локально Redis не нужен — закомментируй `redis_client = RedisConsumer(...)` в `main.py`.

Запуск:

```bash
python main.py
```

Проверка:

```bash
curl "http://localhost:5000/helpInfo"
```

## Что за `verify=False` в `httpx.Client`?

В `core/utils.py`:

```python
session = httpx.Client(verify=False)
```

TLS-сертификаты не проверяются. Это не влияет на API, но при отладке HTTPS-ошибок имей в виду.

## Где смотреть логи?

`logging.basicConfig(level=logging.INFO, ...)` в `main.py`, `core/handler.py` и `redis_consumer/consumer.py`. Логи идут в stdout. В `POST /getCourtData` весь ответ пишется в лог (`logger.info(response)`) — для больших файлов это может быть шумно.

## Кодировка NER-ответа

В `ner_api` ответ читается как `pd.read_json(ner_query.content.decode("windows-1251"), orient="table")`. Если NER вернёт UTF-8, данные будут искажены. Это задокументированное поведение, а не баг.

## Что делать, если `stats.percent` выглядит странно?

`stats()` считает `court` только по первой группе регулярки `(суд$)|(\sсуд\s)` — `values[0]` берёт количество совпадений для `суд$`, вторая группа `(\sсуд\s)` не учитывается. `court_district` считается по `Судебный участок(\s)`. `percent = court_district / (len(df) / 100)`. Для пустого `df` будет деление на ноль (NaN). Учти это при интерпретации.