# Архитектура

## Компоненты

| Компонент | Файл | Роль |
|---|---|---|
| HTTP-слой | `main.py` | Flask-приложение, все маршруты, приём файла, запись/чтение `temp_results/<fantom>.json` |
| Бизнес-логика | `core/handler.py` | Методы `method_one/second/third/union/usa`, обёртки над внешними API |
| Утилиты | `core/utils.py` | `clear_address()` — эвристическая очистка адреса; `stats()` — статистика по результату |
| Redis-обёртка | `redis_consumer/consumer.py` | `RedisConsumer.save_result()` / `get_result()`. В текущем коде **создаётся, но не вызывается** |
| Конфигурация | `settings.py` | `host_flask`, `port_flask`, `host_redis`, `port_redis` |

## Поток данных

```mermaid
flowchart LR
  Client["Клиент"]
  Flask["Flask app<br/>main.py"]
  Handler["core/handler.py"]
  Utils["core/utils.py<br/>clear_address / stats"]
  RedisConsumer["redis_consumer/consumer.py<br/>RedisConsumer"]
  File["temp_results/{fantom}.json"]
  GAR["lk-fl-microservices-prod / fias.nalog.ru"]
  NER["dm-irk.smartdata.dev<br/>/ner-api/search_fias_ner/{region}"]
  Sudrf["sudrf.ru<br/>suggest/address, court_list"]
  FIASNalog["fias-public-service.nalog.ru<br/>GetAddressItemById, GetAddressHint"]

  Client -->|"POST /getCourtData (multipart)"| Flask
  Client -->|"GET /getLastQueryCourt"| Flask
  Flask --> Handler
  Handler --> Utils
  Handler -->|"method_one"| GAR
  Handler -->|"method_two"| NER
  Handler -->|"method_three, get_value, get_court, get_fias"| Sudrf
  Handler -->|"getListCourt2, getListCourtByAddress, getGarInfo*"| FIASNalog
  Flask -->|"json.dump"| File
  Flask -->|"read"| File
  Flask -.->|"создан, но не используется"| RedisConsumer
```

## Как читать диаграмму

- **`POST /getCourtData`** — основной путь: файл → `pandas.read_csv(sep=';')` → выбор метода по `(type_entity, method_key)` → `handler.*` → внешние API → `stats()` → запись `temp_results/<fantom>.json` → ответ.
- **`GET /getLastQueryCourt`** и **`GET /deleteLastQueryCourt`** — работают **с файлом**, не с Redis.
- **Redis-обёртка** создаётся при импорте `main.py` как `redis_client = RedisConsumer(...)`, но `save_result` / `get_result` нигде не вызываются. Если локально Redis не запущен — можно закомментировать эту строку (см. [FAQ](faq.md)).
- **`getCourtByAddress`** и **`getCourtByCadastral`** — «одиночные» эндпоинты, не пишут файл.
- **`getListCourt*`** и **`getGarInfo*`** — тонкие обёртки над `sudrf.ru` и `fias-public-service.nalog.ru`, без обработки ошибок (кроме `/getListCourt` и `/getListCourtByFias`).

## Внешние зависимости

| Сервис | Используется в | Назначение |
|---|---|---|
| `lk-fl-microservices-prod.tech.smartdata.dev:8080` | `search_objectid_with_cadastral_number`, `search_fias_code_with_objectid` | `OBJECTGUID` по кадастровому номеру |
| `dm-irk.smartdata.dev/ner-api/search_fias_ner/{region}` | `ner_api` | ФИАС-коды из адреса моделью NER |
| `sudrf.ru/suggestions/api/4_1/rs/suggest/address` | `request_sudrf` | Подсказки по адресу → `fias_id` |
| `sudrf.ru/api.php?opt=court_list&action=getCourtListByFiasCode&fiasId=...` | `get_court`, `get_court_district` | Список судебных участков по `fias_id` |
| `fias.nalog.ru/ExtendedSearch/GetObjectsByCadastralNumber` | `get_objectId_by_fias_nalog_ru` | `object_id` по кадастровому номеру |
| `fias.nalog.ru/Home/GetSpasSettings` | `get_master_token_fias_nalog_ru` | master-token для SPAS API |
| `fias-public-service.nalog.ru/api/spas/v2.0/*` | `get_info_object_by_objectId_in_fias_nalog_ru`, `get_object_id_by_address_in_fias_nalog_ru` | Полная информация по объекту ГАР |

## Что НЕ описано

Деплой, CI/CD, `Dockerfile`, `docker-compose.yml` — вне рамок этой документации.