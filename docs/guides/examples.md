# Примеры запросов

Все примеры предполагают, что сервис запущен на `http://localhost:5000` (см. `settings.host_flask` / `settings.port_flask`).

## Подготовка

`objects.csv`:

```csv
cadastral_number;address
00:00:000000:00000;г. Иркутск, ул. Трилиссера, д. 85, кв. 112
00:00:000000:00001;г. Иркутск, ул. Рабоче-Крестьянская, д.45, 86
```

## `POST /getCourtData` — основной поиск

cURL:

```bash
curl -X POST "http://localhost:5000/getCourtData?method_key=second&type_entity=f&region=38&fantom=ivan" \
  -F "file=@objects.csv"
```

Python (`requests`):

```python
import requests

with open("objects.csv", "rb") as f:
    r = requests.post(
        "http://localhost:5000/getCourtData",
        params={
            "method_key": "second",
            "type_entity": "f",
            "region": 38,
            "fantom": "ivan",
        },
        files={"file": f},
    )

print(r.status_code)
print(r.json())
```

Python (`httpx`):

```python
import httpx

with open("objects.csv", "rb") as f:
    r = httpx.post(
        "http://localhost:5000/getCourtData",
        params={
            "method_key": "second",
            "type_entity": "f",
            "region": 38,
            "fantom": "ivan",
        },
        files={"file": ("objects.csv", f, "text/csv")},
        timeout=600.0,
    )
print(r.json())
```

Ответ:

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
  "stats": { "undef": "0", "court_district": "1", "court": "0", "percent": "100.0" }
}
```

## `GET /getLastQueryCourt` — последний сохранённый результат

```bash
curl "http://localhost:5000/getLastQueryCourt?fantom=ivan"
```

```python
import requests
r = requests.get("http://localhost:5000/getLastQueryCourt", params={"fantom": "ivan"})
print(r.json())
```

## `GET /deleteLastQueryCourt` — удалить сохранённый результат

```bash
curl "http://localhost:5000/deleteLastQueryCourt?fantom=ivan"
```

## `GET /getCourtByAddress` — один адрес

```bash
curl --get "http://localhost:5000/getCourtByAddress" \
  --data-urlencode "address=г. Иркутск, ул. Трилиссера, д. 85"
```

```python
import requests
r = requests.get(
    "http://localhost:5000/getCourtByAddress",
    params={"address": "г. Иркутск, ул. Трилиссера, д. 85"},
)
print(r.json())
```

## `GET /getCourtByCadastral` — один кадастровый номер

```bash
curl --get "http://localhost:5000/getCourtByCadastral" \
  --data-urlencode "cadastral=00:00:000000:00000"
```

```python
import requests
r = requests.get(
    "http://localhost:5000/getCourtByCadastral",
    params={"cadastral": "00:00:000000:00000"},
)
print(r.json())
```

## `GET /getListCourt` — список судов по адресу

```bash
curl --get "http://localhost:5000/getListCourt" \
  --data-urlencode "region=38" \
  --data-urlencode "address=г. Иркутск, ул. Трилиссера, д. 85"
```

```python
import requests
r = requests.get(
    "http://localhost:5000/getListCourt",
    params={"region": 38, "address": "г. Иркутск, ул. Трилиссера, д. 85"},
)
print(r.json())
```

## `GET /getListCourt2` — список судов по кадастровому номеру

```bash
curl --get "http://localhost:5000/getListCourt2" \
  --data-urlencode "cadastralNumber=00:00:000000:00000"
```

```python
import requests
r = requests.get(
    "http://localhost:5000/getListCourt2",
    params={"cadastralNumber": "00:00:000000:00000"},
)
print(r.json())
```

## `GET /getListCourtByAddress` — список судов по адресу (ФИАС nalog.ru)

```bash
curl --get "http://localhost:5000/getListCourtByAddress" \
  --data-urlencode "address=г. Иркутск, ул. Трилиссера, д. 85"
```

## `GET /getListCourtByFias` — список судов по `fias`

```bash
curl --get "http://localhost:5000/getListCourtByFias" \
  --data-urlencode "fias=00000000-0000-0000-0000-000000000000"
```

## `GET /getGarInfoByCadastral` — полная информация ГАР

```bash
curl --get "http://localhost:5000/getGarInfoByCadastral" \
  --data-urlencode "cadastralNumber=00:00:000000:00000" \
  --data-urlencode "address_type=1"
```

## `GET /getGarInfoByAddress` — полная информация ГАР по адресу

```bash
curl --get "http://localhost:5000/getGarInfoByAddress" \
  --data-urlencode "address=г. Иркутск, ул. Трилиссера, д. 85" \
  --data-urlencode "address_type=1"
```

## `GET /helpInfo` — справка

```bash
curl "http://localhost:5000/helpInfo"
curl "http://localhost:5000/helpInfo?locality=dm"
```