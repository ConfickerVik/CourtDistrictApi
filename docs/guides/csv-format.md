# Формат CSV

`POST /getCourtData` принимает CSV со строгими требованиями.

## Требования

- Кодировка: **UTF-8** (`pd.read_csv(file, sep=';', encoding='utf-8')`).
- Разделитель: **`;`** (точка с запятой).
- Колонки: `cadastral_number`, `address`.
- Файл непустой.

Если файл с запятыми вместо `;` — данные не разберутся, метод вернёт пустой результат или `{"content": null}`.

## Пример

```csv
cadastral_number;address
00:00:000000:00000;г. Иркутск, ул. Трилиссера, д. 85, кв. 112
00:00:000000:00001;г. Иркутск, ул. Рабоче-Крестьянская, д.45, 86
```

## Как передать

```bash
curl -X POST "http://localhost:5000/getCourtData?method_key=second&type_entity=f&region=38&fantom=ivan" \
  -F "file=@objects.csv"
```

Python:

```python
import requests

with open("objects.csv", "rb") as f:
    r = requests.post(
        "http://localhost:5000/getCourtData",
        params={"method_key": "second", "type_entity": "f", "region": 38, "fantom": "ivan"},
        files={"file": f},
    )
print(r.status_code, r.json())
```

## Что делает `clear_address` с полем `address`

Перед отправкой в `sudrf.ru` адрес проходит эвристическую очистку в `core/utils.py::clear_address`. Подробнее — [address-cleaning.md](address-cleaning.md). Если `clear_address` вернул `None`, строка получает `court_name = "Неопределено"`.

## Ограничения

- Методы `first` и `union` проверяют наличие `":"` **только в первой строке** (`data.iloc[0, 0]`). Если в первой строке `:` нет — вернётся пустой результат, даже если в остальных строках `:` есть. См. [../faq.md](../faq.md).
- Файл читается целиком в память (`pd.read_csv`), большие файлы могут вызвать OOM.
- Для `second`/`usa` NER-запрос разбивается на части по 2000 строк (`ner_api`), но внутри `method_two` весь файл держится в памяти.