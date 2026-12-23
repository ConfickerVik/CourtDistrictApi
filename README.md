
# АПИ "Подсудность"

АПИ "Подсудность" для поиска судебных участков по объектам для физических и юридических лиц.

Проект написан при помощи следующих технологий:
- Python 3.9
- Redis
- Gar API
- Ner API


## API

#### Поиск для файла 

```http
  POST /getCourtData
```

| Parameter | Type     | Description                |
| :-------- | :------- | :------------------------- |
| `method_key` | `string` | **Required**. Your API key |
| `type_entity` | `string` | **Required**. Your API key |
| `region` | `string` | **Required**. Your API key |
| `fantom` | `string` | Your API key |

`method_key` может принимать следующие значения:
- first 
- second
- third 
- union 
- usa

`type_entity` может принимать значения:
- f
- u

`region` принимает код региона, например, 38

`fantom` необязательный аргумент, принимает имя пользователя Cuba для сохранения результата по ключу в Redis, по умолчанию принимает значенеие `root`

`file` передается в теле запроса и не является ключом запроса

#### Получение последнего результата 

```http
  GET /getLastQueryCourt
```

| Parameter | Type     | Description                |
| :-------- | :------- | :------------------------- |
| `fantom` | `string` | **Required**. Your API key |

`fantom` принимает имя пользователя Cuba для полученея результата по ключу в Redis в нижнем регистре



## Установка локально

Выполните клонирование репозитория на свой пк

```bash
  git clone ...
```

Создайте вируальное окружение для проекта 

```bash
  python3 -m venv myenv
```

Активируйте виртуальное окружение

```bash
  venv\Scripts\activate.bat - для Windows;
  source venv/bin/activate - для Linux и MacOS.
```

Установите зависимости

```bash
  pip install -r requirements.txt
```

Запустите проект локально

```bash
  python3 main.py
```
## Развертывание

Для развертывания приложения в Docker используйте команду

```bash
  docker-compose up -d --build
```


## Переменные окружения

Переменные для работы приложения зранятся в файле settings.py при развертывании указать хост и порт как flask, так и redis


## Структура

```
├──core
   ├──handler.py                  # Основной обработчик программы
   ├──utils.py                    # Утилиты для поиска по адресу и подсчет статистики 
├──redis_consumer
   ├──consumer.py                 # Работа с Redis
├──.gitignore                     # Файл для исключения файлов и директорий из системы контроля версий
├──docker-compose.yml             # Файл для сборки контейнера
├──Dockerfile                     # Файл c набором инструкций, который нужен для записи образа
├──main.py                        # Файл обработки запросов Flask
├──README.md                      # Описание проекта 
├──requirements.txt               # Файл с зависимостями проекта
└──settings.py                    # Файл настройки портов и хостов

```

## Пример использования

```java
@Override
    public void callAPICourt(String file, String typeEntity, String methodKey, String region){
        RestTemplate restTemplate = new RestTemplate();
        String login = ussource.getUserSession().getUser().getLogin();
        FileSystemResource filecsv = new FileSystemResource(file);
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);
        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("file", filecsv);
        HttpEntity<MultiValueMap<String, Object>> requestEntity = new HttpEntity<>(body, headers);
        UriComponentsBuilder builder = UriComponentsBuilder.fromHttpUrl("http://localhost:5000/getCourtData")
                .queryParam("method_key", methodKey)
                .queryParam("type_entity", typeEntity)
                .queryParam("region", region)
                .queryParam("fantom", login);

        ResponseEntity<String> response = null;
        try {
            log.info("Start API search court district");
            restTemplate.postForEntity(builder.build().toUriString(), requestEntity, String.class);
            log.info("End API search court district");
        } catch (Exception e) {
            log.error("API search court district ERROR: ", e.getMessage());
            mapReasonsToStop.put(CourtDistrictServiceBean.ReasonToStop.EXCEPTION, true);
            throw new RestClientException(e.getMessage());
        }
    }
```


## Документация

ОБЩИЕ правила для использования API:
- Файл должен быть формата csv с кодировкой utf-8 и непустым.
- Названия столбцов: cadastral_number, address.

| cadastral_number      | address   |
| :-------------------- | :-------- |
| `33:**:******:*****`  | `Волгоград, ...`  |

Параметр method_key может принимать следующие значения:
- first - поиск по справочнику ГАР по кадастровому номеру (физики)
- second - поиск при помощи модели NER (физики\юрики)
- third - поиск по адресу (физики\юрики)
- union - объединенный поиск подсудности (физики)
- usa - поиск подсудности по адресу (NER и адрес)(физики\юрики)
Параметр entity может принимать следующие значения:
- Физическое лицо
- Юридическое лицо
Поиск подсудности для физиков:

Если у физического лица известны кадастровый номер и адрес, воспользуйтесь методами 1,2,3,4.

Если у физического лица известен лицевой счет и адрес, воспользуйтесь методами 2,3,5.

Поиск подсудности для юриков:

Для юридического лица воспользуйтесь методами 2,3,5

Все методы возвращают записи с судебными участками, судами и не найденными.

Пример запроса: http://localhost:5000/getCourtData?method_key=second&type_entity=f&region=33

Для поиска через NER или объединенных методов код региона ОБЯЗАТЕЛЕН!"

