# АПИ «Подсудность»

Сервис для определения **судебного участка / суда** по объектам недвижимости. Принимает CSV-файл с колонками `cadastral_number` и `address`, прогоняет каждую строку через один из методов поиска и возвращает результат вместе со статистикой.

## Что делает сервис

- По **кадастровому номеру** получает `OBJECTGUID` через справочник ГАР и находит судебный участок на `sudrf.ru`.
- По **адресу** извлекает ФИАС-код через модель NER (`dm-irk.smartdata.dev/ner-api`) и/или через подсказки `sudrf.ru`.
- Умеет комбинировать методы (`union`, `usa`) и возвращать как найденные, так и неопределённые записи.
- Дополнительно предоставляет «одиночные» эндпоинты (`/getCourtByAddress`, `/getCourtByCadastral` и др.) для разовых запросов без файла.

## Стек

- Python 3.9, Flask + Flask-RESTful
- pandas + pandarallel
- httpx, ujson
- redis (`redis_consumer/consumer.py`, на проде; локально можно закомментировать)
- внешние API: ГАР / ФИАС, NER API, sudrf.ru, `fias-public-service.nalog.ru`

## Быстрый пример

```bash
curl -X POST "http://localhost:5000/getCourtData?method_key=second&type_entity=f&region=38&fantom=ivan" \
  -F "file=@objects.csv"
```

Где `objects.csv`:

```csv
cadastral_number;address
00:00:000000:00000;г. Иркутск, ул. Трилиссера, д. 85, кв. 112
00:00:000000:00001;г. Иркутск, ул. Рабоче-Крестьянская, д.45, 86
```

Подробнее:

- [Архитектура](architecture.md)
- [Общие соглашения API](api/overview.md)
- [Параметры запросов](guides/params.md)
- [Формат CSV](guides/csv-format.md)
- [Примеры запросов](guides/examples.md)
- [FAQ и ограничения](faq.md)