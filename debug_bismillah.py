import json
with open('data/tanzil_uthmani.txt', 'r', encoding='utf-8') as f:
    data = json.load(f)
surahs = data['data']['surahs']
bismillah = 'بسم الله الرحمن الرحيم'
results = []
for s in surahs:
    count = 0
    for ayah in s['ayahs']:
        if bismillah in ayah['text']:
            count += 1
    if count > 0:
        results.append((s['number'], s['englishName'], count))
# Write results to file
with open('bismillah_results.txt', 'w', encoding='utf-8') as out:
    for num, name, count in results:
        out.write('Surah {} ({}): {}\\n'.format(num, name, count))
print('Results written to bismillah_results.txt')
# Also print the first ayah of first surah to a separate file for debugging
first_ayah_text = surahs[0]['ayahs'][0]['text']
with open('debug_first_ayah.txt', 'w', encoding='utf-8') as debug:
    debug.write('First ayah text:\\n')
    debug.write(repr(first_ayah_text))
    debug.write('\\nLength: {}\\n'.format(len(first_ayah_text)))
    debug.write('Bismillah: {}\\n'.format(repr(bismillah)))
    debug.write('Is Bismillah in first ayah? {}\\n'.format(bismillah in first_ayah_text))