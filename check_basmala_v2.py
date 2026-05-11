import json
import re

def strip_arabic_diacritics(s):
    # Remove Arabic diacritics (tashkeel)
    pattern = re.compile(r'[\u064B-\u065F\u0670\u06D6-\u06ED]')
    return pattern.sub('', s)

# The Basmalah without diacritics
basmalah_clean = strip_arabic_diacritics('بسم الله الرحمن الرحيم')

with open('data/tanzil_uthmani.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
surahs = data['data']['surahs']

results = []
for s in surahs:
    count = 0
    for ayah in s['ayahs']:
        text_clean = strip_arabic_diacritics(ayah['text'])
        if basmalah_clean in text_clean:
            count += 1
    if count > 0:
        results.append((s['number'], s['englishName'], count))

# Write results to file
with open('basmalah_results.txt', 'w', encoding='utf-8') as out:
    out.write('Total surahs with Basmalah: {}\\n'.format(len(results)))
    for num, name, count in results:
        out.write('Surah {} ({}): {}\\n'.format(num, name, count))
        if count > 1:
            out.write('  -> This surah has Basmalah {} times\\n'.format(count))