import json
with open('data/tanzil_uthmani.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
surahs = data['data']['surahs']
# Get Surah 2 (index 1)
s = surahs[1]
print('Surah:', s['englishName'])
print('Number of ayahs:', len(s['ayahs']))
for i, ayah in enumerate(s['ayahs'][:3]):  # first three ayahs
    print('Ayah {}: {}'.format(ayah['numberInSurah'], ayah['text'][:100]))