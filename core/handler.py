import httpx
import pandas as pd
import ujson

import logging
from fake_useragent import UserAgent
from core.utils import clear_address

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ],
)
logger = logging.getLogger(__name__)


def method_one(data):
    # поиск фиас кода через справочник ГАР и получение информации через sudrf.ru
    logger.info(f"method_one: {data.head(1)['cadastral_number']}, {data.iloc[0, 0]}")
    if ":" in data.iloc[0, 0]:
        data[['court_name', 'OBJECTGUID']] = data['cadastral_number'].parallel_apply(lambda x: handler_for_method_one(x))
        data['method'] = 'Определение ФИАС по справочнику ГАР'
        return data
    return pd.DataFrame()


def method_two(data, region=None):
    # поиск фиас кода по адресу при помощи модели NER
    data = data.reset_index(drop=True)
    data["id"] = data.index
    try:
        if region is None:
            region = int(data.iloc[0].cadastral_number.split(':')[0])
    except Exception:
        return pd.DataFrame()
    ner_df = ner_api(data, region_code=region)
    if not ner_df.empty:
        dwd = handler_for_method_two(ner_df)
        dwd['method'] = 'Определение ГАР ID и ФИАС, выгрузка по АПИ'
        undef = data[~data['cadastral_number'].isin(dwd['cadastral_number'].to_list())]
        undef['method'] = 'Неопределено'
        res = pd.concat([dwd, undef])
        return res
    return pd.DataFrame()


def method_three(data):
    # поиск фиас кода по адресу через ресурс sudrf.ru
    data[['lk_address_api', 'lk_clear_address', 'OBJECTGUID', 'court_name']] = data.parallel_apply(
        lambda row: get_value(row.address), axis=1)
    data['method'] = 'Получение ФИАС и Суд.участка по адресу'
    return data


def union_work_fiz(data, region=None):
    # Объединение методов 1, 2 и 3 для физиков
    logger.info(f"union_work_fiz: {data.iloc[0,0]}")
    if ":" in data.iloc[0,0]:
        # метод один
        rmo = method_one(data)
        rmo = rmo[rmo['court_name'].str.contains('Судебный')]
        print(round(rmo.shape[0] / (data.shape[0] / 100), 2))
        # метод два
        data_for_ner = data[~data['cadastral_number'].isin(rmo['cadastral_number'].to_list())]
        rmt = method_two(data_for_ner, region=region)
        # те записи, у кого нашли судебки
        rmt = rmt.where(pd.notnull(rmt), None)
        rmt['court_name'].fillna('')
        rmt = rmt[rmt['court_name'].str.contains('Судебный', na=False)]
        res = pd.concat([rmo, rmt])
        print(round(res.shape[0] / (data.shape[0] / 100), 2))
        # метод три
        data_for_api = data[~data['cadastral_number'].isin(res['cadastral_number'].to_list())]
        rmth = method_three(data_for_api)
        rmth = rmth.where(pd.notnull(rmth), None)
        rmth['court_name'].fillna('')
        rmth = rmth[rmth['court_name'].str.contains('Судебный', na=False)]
        res = pd.concat([res, rmth])
        print(round(res.shape[0] / (data.shape[0] / 100), 2))
        undef = data[~data['cadastral_number'].isin(res['cadastral_number'].to_list())]
        undef['method'] = 'Неопределено'
        res = pd.concat([res, undef])
        return res
    return pd.DataFrame()


def union_search_by_address(data, region=None):
    # Объединение методов 2 и 3 для юриков/физиков
    # метод два
    rmt = method_two(data, region=region)
    # те записи, у кого нашли судебки
    rmt = rmt.where(pd.notnull(rmt), None)
    rmt['court_name'].fillna('')
    rmt = rmt[rmt['court_name'].str.contains('Судебный', na=False)]
    print(round(rmt.shape[0] / (data.shape[0] / 100), 2))
    # метод три
    data_for_api = data[~data['cadastral_number'].isin(rmt['cadastral_number'].to_list())]
    rmth = method_three(data_for_api)
    rmth = rmth.where(pd.notnull(rmth), None)
    rmth['court_name'].fillna('')
    rmth = rmth[rmth['court_name'].str.contains('Судебный', na=False)]
    res = pd.concat([rmt, rmth])
    print(round(res.shape[0] / (data.shape[0] / 100), 2))
    undef = data[~data['cadastral_number'].isin(res['cadastral_number'].to_list())]
    undef['method'] = 'Неопределено'
    res = pd.concat([res, undef])
    return res


def search_objectid_with_cadastral_number(cn):
    try:
        with httpx.Client(timeout=30.0) as session:
            objectid_query = session.get(url="getObjectIdByCadastralNumber?cadastralNumber=" + cn)
    except Exception:
        return False

    if objectid_query.status_code == 200:
        return bytes.decode(objectid_query.content, encoding='utf-8')
    else:
        return False


def search_fias_code_with_objectid(objectid):
    try:
        with httpx.Client(timeout=30.0) as session:
            house_object = session.get(url="getHouseObjectByObjectId?objectId=" + objectid)
    except Exception:
        return False

    if house_object.status_code == 200:
        content = bytes.decode(house_object.content, encoding='utf-8')
        content = ujson.loads(content)
        if content:
            return content.get('objectGuid')
    else:
        return False


def get_court_district(fias_code):
    try:
        with httpx.Client(timeout=30.0) as session:
            court_query = session.get(url="https://sudrf.ru/api.php?opt=court_list&action=getCourtListByFiasCode&fiasId=" + fias_code)
    except Exception:
        return False

    if court_query.status_code == 200:
        content = bytes.decode(court_query.content, encoding='utf-8')
        content = ujson.loads(content)
        if content["list"]:
            return content["list"][0]["ZNACHATR"]
        else:
            return ''
    else:
        return ''


def ner_api(df, region_code):
    params = {"depth": "house", "width": "full", "type": "fias"}
    logger.info("запрос в NER")
    logger.info(type(region_code))

    parts_df = [df[i:i+2000] for i in range(0, len(df), 2000)]
    ner_df = pd.DataFrame()
    for part in parts_df:
        logger.info("старт запроса на 2к")
        try:
            with httpx.Client(timeout=None) as session:
                ner_query = session.post(
                    f'ner-api/search_fias_ner/{region_code}', json={"params": params, "data": part.to_json()}
                )
        except Exception as e:
            logger.error(e)
            return pd.DataFrame()
        logger.info("проверка результатов NER")
        if ner_query.status_code == 200:
            ner_query = pd.read_json(ner_query.content.decode("windows-1251"), orient="table")
            ner_df = pd.concat([ner_df, ner_query])
            logger.info(ner_df.shape[0])

    if ner_df.empty:
        return pd.DataFrame()
    else:
        return ner_df


def get_court(fias_id):
    if isinstance(fias_id, float):
        return ''

    HEADERS = {
        "User-Agent": UserAgent().random
    }

    code = 0
    counter = 0
    while code != 200:
        try:
            with httpx.Client(timeout=30.0) as session:
                court = session.get(
                    f"https://sudrf.ru/api.php?opt=court_list&action=getCourtListByFiasCode&fiasId={fias_id}&page=1",
                    headers=HEADERS
                )
            code = court.status_code
        except:
            code = 0

        counter += 1

        if counter > 20:
            return

    courts = ujson.loads(court.text)["list"]
    if courts:
        return courts
    else:
        return ''


def request_sudrf(address):
    payload = {"query": address, "from_bound": {"value": "region"}, "to_bound": {"value": "house"}}

    code = 0
    counter = 0
    while code != 200:
        try:
            with httpx.Client(timeout=30.0) as session:
                address_temp = session.post("https://sudrf.ru/suggestions/api/4_1/rs/suggest/address", json=payload)
            code = address_temp.status_code
        except:
            code = 0

        counter += 1

        if counter > 20:
            return None
    try:
        suggestions = ujson.loads(address_temp.text)["suggestions"]
    except Exception as e:
        return None

    return suggestions


def get_value(address):
    address = clear_address(address)

    if not address:
        return pd.Series(['', '', '', 'Неопределено'])

    suggestions = request_sudrf(address)

    if suggestions is None:
        return pd.Series(['', '', '', 'Неопределено'])

    if len(suggestions) > 0:
        address_api = suggestions[0]["value"]
        fias_id = suggestions[0]["data"]["fias_id"]
        courts = get_court(fias_id)
        court = 'Неопределено'
        if courts:
            court = courts[0]["ZNACHATR"]

        return pd.Series([address_api, address, fias_id, court])
    else:
        return pd.Series(['', '', '', 'Неопределено'])


def handler_for_method_one(cad_num):
    id_obj = search_objectid_with_cadastral_number(cad_num)
    if id_obj:
        fias = search_fias_code_with_objectid(id_obj)
        if fias:
            court = get_court_district(fias)
            if court:
                return pd.Series([court, fias])
            return pd.Series(['Неопределено', ''])
        return pd.Series(['Неопределено', ''])
    return pd.Series(['Неопределено', ''])


def handler_for_method_two(ner_data):
    logger.info("Запрос судебных участков для метода 2")
    # разделение на три фрейма
    # ФИАС до дома
    ner_house_guid = ner_data[~(ner_data['house_fias'].isna())][['cadastral_number', 'address', 'house_fias']]
    ner_house_guid = ner_house_guid.rename(columns={"house_fias":"OBJECTGUID"})
    # ФИАС до улицы
    ner_street_guids = ner_data[~(ner_data['street_fias'].isna())][['cadastral_number', 'address', 'street_fias']]
    ner_street_guids = ner_street_guids.rename(columns={"street_fias":"OBJECTGUID"})
    # ФИАС до месторасположения
    ner_locality_guids = ner_data[~(ner_data['locality_fias'].isna())][['cadastral_number', 'address', 'locality_fias']]
    ner_locality_guids = ner_locality_guids.rename(columns={"locality_fias":"OBJECTGUID"})
    # объединение всех фиас и удаление повторений
    guids = pd.concat([ner_house_guid, ner_street_guids, ner_locality_guids])
    del ner_house_guid
    del ner_street_guids
    del ner_locality_guids
    guids = guids.drop_duplicates(subset=['cadastral_number'], keep='first')
    # поиск судебного участка
    if not guids.empty:
        guids['court_name'] = guids['OBJECTGUID'].parallel_apply(get_court_district)
        return guids
    return pd.DataFrame(columns=guids.columns)


def get_fias(address):
    address = clear_address(address)

    if not address:
        return 'Неопределено'

    suggestions = request_sudrf(address)
    if suggestions is None:
        return 'Неопределено'
    if len(suggestions) > 0:
        fias_id = suggestions[0]["data"]["fias_id"]
        return fias_id
    else:
        return 'Неопределено'

def get_objectId_by_fias_nalog_ru(cadastral_number):
    url = "https://fias.nalog.ru/ExtendedSearch/GetObjectsByCadastralNumber"
    form = {"cadastralNumber": cadastral_number}

    with httpx.Client(timeout=30.0) as session:
        response = session.post(url, data=form)

    if response.status_code != 200:
        return None

    objectIds_list = ujson.loads(response.text)["ObjectIds"]
    objectId = objectIds_list[0] if objectIds_list else None

    return objectId


def get_master_token_fias_nalog_ru():
    url = "https://fias.nalog.ru/Home/GetSpasSettings?url=https%3A%2F%2Ffias.nalog.ru%2FSearch%2FExtended%23"

    with httpx.Client(timeout=30.0) as session:
        response = session.get(url)

    if response.status_code != 200:
        return None

    content = bytes.decode(response.content, encoding='utf-8')
    content = ujson.loads(content)
    if content:
        return content.get('Token')
    return None


def get_info_object_by_objectId_in_fias_nalog_ru(objectId, address_type = 1):
    # address_type указывает на административное деление (1) или муниципальное (2)
    url = f"https://fias-public-service.nalog.ru/api/spas/v2.0/GetAddressItemById?object_id={objectId}&address_type={address_type}"

    token = get_master_token_fias_nalog_ru()

    if token:
        headers = {
            "master-token": token
        }

        with httpx.Client(timeout=30.0) as session:
            response = session.get(url, headers=headers)

        if response.status_code != 200:
            return None

        content = bytes.decode(response.content, encoding='utf-8')
        content = ujson.loads(content)

        return content
    return None


def get_content_by_object_id(object_id):
    content = get_info_object_by_objectId_in_fias_nalog_ru(object_id)
    if content:
        address = content["addresses"][0]
        hierarchy = address["hierarchy"]

        fias_house = None
        for item in hierarchy:
            if item["object_type"] == "house":
                fias_house = item["object_guid"]

        courts = get_court(fias_id=fias_house)

        if courts:
            temp = {}
            for elem in courts:
                temp[elem["VNKOD"][2:4]] = elem["ZNACHATR"]
            temp["fias"] = fias_house

            return temp
    return None

def search_court_list(cadastral_number):
    object_id = get_objectId_by_fias_nalog_ru(cadastral_number)
    if object_id:
        return get_content_by_object_id(object_id)

    return None

def get_object_id_by_address_in_fias_nalog_ru(address):
    url = "https://fias-public-service.nalog.ru/api/spas/v2.0/GetAddressHint"
    payload = {"searchString":f"{address}","addressType":2,"searchNonActive":False}

    token = get_master_token_fias_nalog_ru()

    if token:
        headers = {
            "master-token": token
        }

        with httpx.Client(timeout=30.0) as session:
            response = session.post(url, json=payload, headers=headers)

        if response.status_code != 200:
            return None

        content = bytes.decode(response.content, encoding='utf-8')
        content = ujson.loads(content)

        # считаем, что это самое релевантное совпадение
        if content["hints"]:
            return content["hints"][0]["object_id"]

        return None

def search_court_list_by_address(address):
    object_id = get_object_id_by_address_in_fias_nalog_ru(address)
    if object_id:
        return get_content_by_object_id(object_id)


def get_gar_info_by_cadastral_in_fias(cadastral_number, address_type = 1):
    object_id = get_objectId_by_fias_nalog_ru(cadastral_number)
    if object_id:
        content = get_info_object_by_objectId_in_fias_nalog_ru(object_id, address_type)
        if content:
            return content
        return None

def get_gar_info_by_address_in_fias(address, address_type = 1):
    object_id = get_object_id_by_address_in_fias_nalog_ru(address)
    if object_id:
        content = get_info_object_by_objectId_in_fias_nalog_ru(object_id, address_type)
        if content:
            return content
    return None