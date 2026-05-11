import json
import unicodedata

def strip_diacritics(s):
    # Replace ALIF WASLA with ALIF
    s = s.replace('\u0671', '\u0627')
    # Normalize to decomposed form and remove combining characters
    normalized = unicodedata.normalize('NFD', s)
    return ''.join(c for c in normalized if not unicodedata.combining(c))

with open('data/tanzil_uthmani.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
surahs = data['data']['surahs']

# Get the first ayah of the first surah
first_ayah = surahs[0]['ayahs'][0]['text']
print('Original:', repr(first_ayah))

# Clean it
cleaned = strip_diacritics(first_ayah)
print('Cleaned:', repr(cleaned))

# The Basmalah we are looking for (without diacritics)
basmalah = 'بسم الله الرحمن الرحيم'
print('Basmalah:', repr(basmalah))
print('Basmalah cleaned:', repr(strip_diacritics(basmalah)))

# Check if the cleaned Basmalah is in the cleaned ayah
print('Is cleaned Basmalah in cleaned ayah?', strip_diacritics(basmalah) in cleaned)

# Now let's check all surahs for occurrences of the Basmalah (with more than one)
results = []
for s in surahs:
    count = 0
    for ayah in s['ayahs']:
        if strip_diacritics(basmalah) in strip_diacritics(ayah['text']):
            count += 1
    if count > 0:
        results.append((s['number'], s['englishName'], count))

print('\nSurahs with Basmalah:')
for num, name, count in results:
    print('Surah {} ({}): {}'.format(num, name, count))
    if count > 1:
        print('  -> This surah has Basmalah {} times'.format(count))

# Write to file
with open('basmalah_results_final.txt', 'w', encoding='utf-8') as out:
    out.write('Total surahs with Basmalah: {}\n'.format(len(results)))
    for num, name, count in results:
        out.write('Surah {} ({}): {}\n'.format(num, name, count))
        if count > 1:
            out.write('  -> This surah has Basmalah {} times\n'.format(count))