import json
import re

def strip_arabic_diacritics(s):
    pattern = re.compile(r'[\u064B-\u065F\u0670\u06D6-\u06ED]')
    return pattern.sub('', s)

with open('data/tanzil_uthmani.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
surahs = data['data']['surahs']
first_ayah = surahs[0]['ayahs'][0]['text']
with open('debug_output.txt', 'w', encoding='utf-8') as out:
    out.write('Original: {}\\n'.format(repr(first_ayah)))
    cleaned = strip_arabic_diacritics(first_ayah)
    out.write('Cleaned: {}\\n'.format(repr(cleaned)))
    basmalah = 'بسم الله الرحمن الرحيم'
    out.write('Basmalah: {}\\n'.format(repr(basmalah)))
    basmalah_cleaned = strip_arabic_diacritics(basmalah)
    out.write('Basmalah cleaned: {}\\n'.format(repr(basmalah_cleaned)))
    out.write('Is basmalah_cleaned in cleaned? {}\\n'.format(basmalah_cleaned in cleaned))
    # Now check all surahs
    results = []
    for s in surahs:
        count = 0
        for ayah in s['ayahs']:
            text_clean = strip_arabic_diacritics(ayah['text'])
            if basmalah_cleaned in text_clean:
                count += 1
        if count > 0:
            results.append((s['number'], s['englishName'], count))
    out.write('\\nTotal surahs with Basmalah: {}\\n'.format(len(results)))
    for num, name, count in results:
        out.write('Surah {} ({}): {}\\n'.format(num, name, count))
        if count > 1:
            out.write('  -> This surah has Basmalah {} times\\n'.format(count))