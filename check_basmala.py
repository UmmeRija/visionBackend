import json
import re

def strip_arabic_diacritics(s):
    # Remove Arabic diacritics (tashkeel)
    # Arabic diacritics range: 064B-065F, 0670, 06D6-06ED
    # Also remove Quranic annotation signs: 06D6-06ED, 06DD, 06DE, 06DF, 06E0-06E4, 06E7, 06E8
    # We'll use a regex to remove characters in the ranges: 
    #   \u064B-\u065F, \u0670, \u06D6-\u06ED
    # Note: We also want to keep the basic Arabic letters and numbers, punctuation, etc.
    # We'll remove the diacritics and also the shadda, etc.
    # Additionally, remove the small alif (0670) if desired.
    # We'll also remove the sukun, etc.
    # Let's use a regex pattern that matches these ranges.
    pattern = re.compile(r'[\u064B-\u065F\u0670\u06D6-\u06ED]')
    return pattern.sub('', s)

# The Basmalah without diacritics
basmalah_clean = strip_arabic_diacritics('بسم الله الرحمن الرحيم')
print('Basmalah cleaned:', repr(basmalah_clean))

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
        if count > 1:
            print('Surah {} ({}): {} Basmalah'.format(s['number'], s['englishName'], count))

print('\\nTotal surahs with Basmalah:', len(results))
# Write to file
with open('basmalah_count.txt', 'w', encoding='utf-8') as out:
    for num, name, count in results:
        out.write('Surah {} ({}): {}\\n'.format(num, name, count))