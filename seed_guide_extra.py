import sqlite3

def seed_remaining_islamic_guide():
    db_path = 'data/quran.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Duas (Qunoot, Janaza, etc.)
    duas = [
        ('qunoot_witr', 'Dua-e-Qunoot', 'Supplication for Witr', 'اللَّهُمَّ إِنَّا نَسْتَعِينُكَ وَنَسْتَغْفِرُكَ...', 'Ae Allah hum Tujh hi se madad chahte hain...', 'Dua parhein.', 'qunoot'),
        ('janaza_adult', 'Dua-e-Janaza (Adult)', 'Funeral Prayer (Adult)', 'اللَّهُمَّ اغْفِرْ لِحَيِّنَا وَمَيِّتِنَا...', 'Ae Allah! Hamare zindo aur mauto ko muaf farma...', 'Namaz-e-Janaza ki teesri takbeer ke baad parhein.', 'janaza')
    ]
    cursor.executemany("INSERT OR REPLACE INTO duas (dua_key, title_urdu, title_english, arabic_text, urdu_translation, notes, category) VALUES (?,?,?,?,?,?,?)", duas)
    
    # 2. Adhkar
    adhkar = [
        (1, 'tasbih', 'SubhanAllah', 'سُبْحَانَ اللَّهِ', 'Paak hai Allah', 33, 'all'),
        (2, 'tahmeed', 'Alhamdulillah', 'الْحَمْدُ لِلَّهِ', 'Tamam tareef Allah ke liye', 33, 'all'),
        (3, 'takbeer', 'Allahu Akbar', 'اللَّهُ أَكْبَرُ', 'Allah sab se bara hai', 34, 'all')
    ]
    cursor.executemany("INSERT OR REPLACE INTO after_namaz_adhkar (adhkar_order, type, title_urdu, arabic_text, urdu_translation, repeat_count, recommended_after) VALUES (?,?,?,?,?,?,?)", adhkar)
    
    # 3. Juma Guide
    juma = [
        (1, 'Ghusl', 'Juma ke din ghusl karna sunnat hai.', 'Ghusl karein.', 'sunnat'),
        (2, 'Surah Kahf', 'Juma ke din Surah Kahf parhne ki bari fazilat hai.', 'Surah Kahf ki tilawat karein.', 'tilawat')
    ]
    cursor.executemany("INSERT OR REPLACE INTO juma_guide (item_order, title_urdu, description_urdu, arabic_text, category) VALUES (?,?,?,?,?)", juma)
    
    # 4. Special Surahs
    special = [
        (36, 'Yaseen', 'يس', 'Surah Yaseen', 83, 'daily', 'Morning', 'Quran ka dil hai.', 1),
        (67, 'Mulk', 'الملك', 'Surah Mulk', 30, 'daily', 'Night', 'Azab-e-qabr se bachati hai.', 2)
    ]
    cursor.executemany("INSERT OR REPLACE INTO special_surahs (surah_number, name_arabic, name_urdu, name_english, total_ayahs, category, recommended_time, fazilat_urdu, display_order) VALUES (?,?,?,?,?,?,?,?,?)", special)
    
    conn.commit()
    conn.close()
    print("[Success] All remaining Islamic Guide data seeded!")

if __name__ == "__main__":
    seed_remaining_islamic_guide()
