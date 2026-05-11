import json
import re

def strip_arabic_diacritics(s):
    pattern = re.compile(r'[\u064B-\u065F\u0670\u06D6-\u06ED]')
    return pattern.sub('', s)

with open('data/tanzil_uthmani.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
surahs = data['data']['surahs']
first_ayah = surahs[0]['ayahs'][0]['text']
print('Original:', repr(first_ayah))
cleaned = strip_arabic_diacritics(first_ayah)
print('Cleaned:', repr(cleaned))
basmalah = 'بسم الله الرحمن الرحيم'
print('Basmalah:', repr(basmalah))
basmalah_cleaned = strip_arabic_diacritics(basmalah)
print('Basmalah cleaned:', repr(basmalah_cleaned))
print('Is basmalah_cleaned in cleaned?', basmalah_cleaned in cleaned)