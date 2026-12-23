import httpx
import pandas as pd
import re

pd.set_option('display.max_colwidth', None)

session = httpx.Client(verify=False)

PROC_NUM = 4

exclude = [
    r'внутригородской\sрайон',
    r'внутригородской\sокруг',
    r'городской округ',
    r'Помещения\s',
    r'помещения\s',
    r'помещение\s',
    r'б/н',
    r'гаражный\sбокс',
    r'пом\s',
    r'лит\.',
    r'апартаменты\s',
    r'апартамент\s',
    r'[Кк]урортный\sмногофункциональный\sкомплекс\s',
    r'стр\.\s',
    r'строение',
    r'квартал\sзастройки'
    r'район\sКурортного\sгородка',
    r'напротив\sадминистративного\sздания',
    r'квартира\s',
    r'муниципальный\sрайон',
    r'городское\sпоселение',
    r'относительно\sориентира',
    r'расположенного\sв\sграницах',
    r'квартал\sзастройки'
    r'номер\sна\sэтаже\s'
]

replace_text = [
    r'на земельном участке расположен жилой',
    r'з/у',
    r'в\sрайоне\s',
    r'с/т',
    r'c\\т',
    r'здание\s',
    r'при\sжилом\sдоме'
]

cut_part_text = [
    r'оздоровительный\sкомплекс',
    r'нежилые\sпомещения'
]


def clear_address(adr):
    if not adr:
        return None
    try:
        adr = re.sub(pattern=r'\s+', string=adr, repl=' ')

        adr = adr.replace(r'&#x0d,', '')

        adr = adr.replace('"', '')

        adr = adr.replace('(', '')
        adr = adr.replace(')', '')

        for repl_text in replace_text:
            if re.search(pattern=repl_text, string=adr):
                adr = re.sub(pattern=r'дома\s', string=adr, repl='дом ')
            adr = re.sub(pattern=repl_text, string=adr, repl=' ')

        for cut_part in cut_part_text:
            search_part = re.search(pattern=cut_part, string=adr.lower())
            if search_part:
                adr = adr[:search_part.start() - 2].strip()

        parts = adr.split(',')
        cl_parts = []

        for part in parts:
            bad_part = False
            for exc in exclude:
                src_exc = re.search(pattern=exc, string=part.strip())
                if src_exc:
                    bad_part = True
                    break

            if not bad_part:
                cl_parts.append(part)
                bad_part = False

        adr = ', '.join(cl_parts)
        adr = adr.replace('№', '')

        if (re.search(pattern=r'г\.\s?', string=adr) or re.search(pattern=r'город\s', string=adr)) and (
                re.search(pattern=r'р-он', string=adr) or re.search(pattern=r'район', string=adr) or re.search(
                pattern=r'р-н', string=adr)):
            search_district = re.search(pattern=r'(п|с)\.\s?[А-я]{1,}\s?[А-я]*', string=adr)
            if search_district:
                adr1 = adr[:search_district.start()]
                adr2 = adr[search_district.end() + 2:]
                adr = adr1 + adr2

        search_hutor = re.search(pattern=r'х\.\s[А-я]{1,}', string=adr)
        if search_hutor:
            adr = adr[:search_hutor.end()]
            return adr

        search_flat = re.search(pattern=r'(кв|к)\.\s?', string=adr)
        if search_flat:
            adr = adr[:search_flat.start() - 3]

        search_uchastok = re.search(pattern=r'(участок\s)|(уч\.)', string=adr)
        if search_uchastok:
            adr = adr[:search_uchastok.start() - 3]

        search_pom = re.search(pattern=r'(пом|помещ)\.\s?', string=adr)
        if search_pom:
            adr = adr[:search_pom.start() - 3]
    except Exception as e:
        return None
    return adr


def stats(df):
    statistic = {}
    if "court_name" in df.columns:
        court = df['court_name'].str.extract(r'(суд$)|(\sсуд\s)', flags=re.IGNORECASE).count().values[0]
        court_district = df['court_name'].str.extract(r'Судебный участок(\s)', flags=re.IGNORECASE).count().values[0]
    else:
        court = 0
        court_district = 0
    cd_percent = round(court_district / (df.shape[0] / 100), 2)
    statistic['undef'] = str(df.shape[0] - court - court_district)
    statistic['court_district'] = str(court_district)
    statistic['court'] = str(court)
    statistic['percent'] = str(cd_percent)
    return statistic
