import json
with open('data/tanzil_uthmani.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
surahs = data['data']['surahs']
bismillah = 'بسم الله الرحمن الرحيم'
for s in surahs:
    count = 0
    for ayah in s['ayahs']:
        if bismillah in ayah['text']:
            count += 1
    if count > 1:
        print('Surah {} ({}): {} occurrences'.format(s['number'], s['englishName'], count))