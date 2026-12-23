import json
import os
import pandas as pd
import werkzeug
import settings
from pandarallel import pandarallel
from flask import Flask, request, jsonify
from flask_restful import Api, reqparse

from core import handler
from core.handler import (
    method_one,
    method_two,
    method_three,
    union_work_fiz,
    union_search_by_address,
    logger,
    search_court_list,
    search_court_list_by_address,
    get_gar_info_by_cadastral_in_fias,
    get_gar_info_by_address_in_fias
)
from core.utils import stats
from redis_consumer.consumer import RedisConsumer

pandarallel.initialize(progress_bar=True)
pd.options.mode.copy_on_write = True

redis_client = RedisConsumer(host=settings.host_redis, port=settings.port_redis)
app = Flask(__name__)
api = Api(app)
parser = reqparse.RequestParser()
parser.add_argument('file', type=werkzeug.datastructures.FileStorage, location='files')
if not os.path.exists("temp_results"):
    os.mkdir("temp_results")


@app.route("/getCourtData", methods=['POST'])
def main():
    dictionary = {
        "f": {
            "first": method_one,
            "second": method_two,
            "third": method_three,
            "union": union_work_fiz,
            "usa": union_search_by_address
        },
        "u": {
            "second": method_two,
            "third": method_three,
            "usa": union_search_by_address,
        }
    }

    res = pd.DataFrame()
    args = parser.parse_args()
    file = args['file']
    method_key = request.args.get('method_key')
    type_entity = request.args.get('type_entity')
    region_code = request.args.get('region')
    fantom = request.args.get('fantom') if request.args.get('fantom') else "root"
    data = pd.read_csv(file, sep=';', encoding='utf-8')

    try:
        get_handler = dictionary.get(type_entity).get(method_key)
        if method_key == 'second' or method_key == 'union' or method_key == 'usa':
            res = get_handler(data, region=region_code)
        else:
            res = get_handler(data)
        res['type_entity'] = 'физ.лицо' if type_entity == 'f' else 'юр.лицо'
    except Exception as e:
        print(e)
        return jsonify({"content": None})

    if not res.empty:

        filepath = os.path.join("temp_results", fantom + ".json")

        if os.path.exists(filepath):
            os.remove(filepath)
            logger.info(f"файл {fantom}.json был успешно удален")
        
        response = {
            "court": json.loads(res.to_json(orient="records")),
            "stats": stats(res)
        }
        logger.info(response)
        with open(filepath, "w") as temp_file:
            json.dump(response, temp_file)
        return jsonify(response)
    else:
        return jsonify({"content": None})


@app.route("/getLastQueryCourt", methods=["GET"])
def get_last_query():
    fantom = request.args.get('fantom')
    logger.info(fantom)
    filepath = os.path.join("temp_results", fantom + ".json")
    if os.path.exists(filepath):
        with open(filepath, "r") as temp_file:
            response = json.load(temp_file)
        if response:
            return jsonify(response)
        return jsonify({"content": None})
    else:
        return jsonify({"content": None})

@app.route("/deleteLastQueryCourt", methods=["GET"])
def delete_last_query():
    fantom = request.args.get('fantom')
    logger.info(fantom)
    filepath = os.path.join("temp_results", fantom + ".json")
    if os.path.exists(filepath):
        os.remove(filepath)
        logger.info(f"файл {fantom}.json был успешно удален")
        return jsonify({"successful": True})
    else:
        return jsonify({"successful": False})


@app.route("/getCourtByAddress", methods=["GET"])
def get_court_by_address():
    address = request.args.get("address")
    content = {
        "cadastral_number": None,
        "address": None,
        "OBJECTGUID": None,
        "court_name": None,
        "method": "Поиск по одному адресу"
    }
    try:
        data = handler.get_value(address=address)
        if data.iloc[0] != '':
            content["address"] = data.iloc[0]
            content["OBJECTGUID"] = data.iloc[2]
            content["court_name"] = data.iloc[3]
            return jsonify(content)
        return jsonify(content)
    except Exception as e:
        logger.error(e)
        return jsonify(content)


@app.route("/getCourtByCadastral", methods=["GET"])
def get_court_by_cadastral():
    cadastral_number = request.args.get("cadastral")
    content = {
        "cadastral_number": None,
        "address": None,
        "OBJECTGUID": None,
        "court_name": None,
        "method": "Поиск по одному кадастру"
    }
    try:
        data = handler.handler_for_method_one(cad_num=cadastral_number)
        if data.iloc[0] != 'Неопределено':
            content["cadastral_number"] = cadastral_number
            content["OBJECTGUID"] = data.iloc[1]
            content["court_name"] = data.iloc[0]
            return jsonify(content)
        return jsonify(content)
    except Exception as e:
        logger.error(e)
        return jsonify(content)


@app.route("/getListCourt", methods=['GET'])
def get_list_court():
    response = {"content": None}
    region = request.args.get("region")
    address = request.args.get("address")
    try:
        fias = handler.get_fias(address=address)
        if fias == "Неопределено":
            return jsonify(response)
        courts = handler.get_court(fias_id=fias)
        if not courts:
            return jsonify(response)
        logger.info(courts)
        temp = {}
        for elem in courts:
            # if region == elem["VNKOD"][:2]:
            temp[elem["VNKOD"][2:4]] = elem["ZNACHATR"]
        temp["fias"] = fias
        response["content"] = temp
        return jsonify(response)
    except Exception as e:
        logger.error(e)
        return jsonify(response)


@app.route("/getListCourt2", methods=["GET"])
def get_list_court_by_fias():
    response = {"content": None}
    cadastral_number = request.args.get("cadastralNumber")
    response["content"] = search_court_list(cadastral_number)
    return jsonify(response)


@app.route("/getListCourtByAddress", methods=["GET"])
def get_list_court_by_address():
    response = {"content": None}
    address = request.args.get("address")
    response["content"] = search_court_list_by_address(address)
    return jsonify(response)


@app.route("/getGarInfoByCadastral")
def get_gar_info_by_cadastral():
    response = {"content": None}
    cadastral_number = request.args.get("cadastralNumber")
    address_type = request.args.get("address_type") if request.args.get("address_type") else 1
    response["content"] = get_gar_info_by_cadastral_in_fias(cadastral_number, address_type)
    return jsonify(response)


@app.route("/getGarInfoByAddress")
def get_gar_info_by_address():
    response = {"content": None}
    address = request.args.get("address")
    address_type = request.args.get("address_type") if request.args.get("address_type") else 1
    response["content"] = get_gar_info_by_address_in_fias(address, address_type)
    return jsonify(response)


@app.route("/getListCourtByFias", methods=['GET'])
def getListCourtByFias():
    response = {"content": None}
    fias = request.args.get("fias")
    try:
        if fias:
            courts = handler.get_court(fias_id=fias)
            if not courts:
                return jsonify(response)
            logger.info(courts)
            temp = {}
            for elem in courts:
                # if region == elem["VNKOD"][:2]:
                temp[elem["VNKOD"][2:4]] = elem["ZNACHATR"]
            temp["fias"] = fias
            response["content"] = temp
            return jsonify(response)
        return jsonify(response)
    except Exception as e:
        logger.error(e)
        return jsonify(response)


@app.route("/helpInfo", methods=['GET'])
def help():
    locality = request.args.get('locality', default='nodm')

    data_help = {
        "dm":
            "ОБЩИЕ правила для использования API:\n" +
            "\t1) Файл должен быть формата csv с кодировкой utf-8 и непустым.\n" +
            "\t2) Названия столбцов: cadastral_number, address.\n\n" +
            "Методы обработки:\n" +
            "\t1) Поиск по справочнику ГАР (физики)\n" +
            "\t2) Поиск при помощи модели NER (физики\юрики) \n" +
            "\t3) Поиск по адресу через сервис sudrf.ru (физики\юрики)\n" +
            "\t4) Объединенный поиск подсудности (физики)\n" +
            "\t5) Поиск подсудности по адресу (NER и адрес) (физики\юрики)\n\n" +
            "Тип лица:\n" +
            "\t1) Физическое лицо\n" +
            "\t2) Юридическое лицо\n\n" +
            "Поиск подсудности для физиков:\n" +
            "\tЕсли у физического лица известны кадастровый номер и адрес, воспользуйтесь методами 1,2,3,4.\n" +
            "\tЕсли у физического лица известен лицевой счет и адрес, воспользуйтесь методами 2,3,5\n\n" +
            "Поиск подсудности для юриков:\n" +
            "\tДля юридического лица воспользуйтесь методами 2,3,5\n\n" +
            "Объединенные методы возвращают все записи с судебными участками и не найденными.\n" +
            "Для поиска через NER или объединенного метода код региона ОБЯЗАТЕЛЕН!",
        "nodm":
            "ОБЩИЕ правила для использования API:\n" +
            "\t1) Файл должен быть формата csv с кодировкой utf-8 и непустым.\n" +
            "\t2) Названия столбцов: cadastral_number, address.\n\n" +
            "Параметр method_key может принимать следующие значения:\n" +
            "\t1) first - поиск по справочнику ГАР по кадастровому номеру (физики)\n" +
            "\t2) second - поиск при помощи модели NER (физики\юрики)\n" +
            "\t3) third - поиск по адресу (физики\юрики)\n" +
            "\t4) union - объединенный поиск подсудности (физики)\n" +
            "\t5) usa - поиск подсудности по адресу (NER и адрес)(физики\юрики)\n\n" +
            "Параметр entity может принимать следующие значения:\n" +
            "\t1) Физическое лицо\n" +
            "\t2) Юридическое лицо\n\n" +
            "Поиск подсудности для физиков:\n" +
            "\tЕсли у физического лица известны кадастровый номер и адрес, воспользуйтесь методами 1,2,3,4.\n" +
            "\tЕсли у физического лица известен лицевой счет и адрес, воспользуйтесь методами 2,3,5\n\n" +
            "Поиск подсудности для юриков:\n" +
            "\tДля юридического лица воспользуйтесь методами 2,3,5\n\n" +
            "Объединенные методы возвращают все записи с судебными участками и не найденными.\n" +
            "пример запроса: /getCourtData?method_key=union&type_entity=f\n" +
            "Для поиска через NER или объединенного метода код региона ОБЯЗАТЕЛЕН!",
    }
    return jsonify({"content": data_help[locality]})


if __name__ == "__main__":
    app.run(host=settings.host_flask, port=settings.port_flask)
