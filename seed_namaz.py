import sqlite3

def seed_complete_namaz():
    db_path = 'data/quran.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Pehle purana sample data clear karein
    cursor.execute("DELETE FROM namaz_steps WHERE category='salah'")
    
    steps = [
        (1, 'Niyat', 'Intention', 'نويت أن أصلي لله تعالى أربع ركعات صلاة الظهر...', 'Main niyat karta/karti hoon Allah ke liye...', 
         'Kharray ho kar Qibla rukh niyat karein.', 'Kharray ho kar Qibla rukh niyat karein.', 1, 'salah'),
        
        (2, 'Takbeer-e-Tahreema', 'Opening Takbeer', 'الله أكبر', 'Allah sab se bara hai', 
         'Dono hath kaano tak uthayein ke hatheliyan qibla rukh hon aur phir naaf ke niche hath bandh lein.', 
         'Dono hath kandho tak uthayein (dupattay se bahar na nikalein) aur seenay par hath bandh lein.', 1, 'salah'),
        
        (3, 'Sana', 'Glorification', 'سُبْحَانَكَ اللَّهُمَّ وَبِحَمْدِكَ وَتَبَارَكَ اسْمُكَ...', 'Pak hai Tu ae Allah aur Teri hi tareef hai...', 
         'Hath naaf ke niche bandhay rakhein aur sana parhein.', 
         'Hath seenay par bandhay rakhein aur sana parhein.', 0, 'salah'),
        
        (4, 'Qiyam (Surah Fatiha)', 'Standing Recitation', 'بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ. الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ...', 'Allah ke naam se shuru... Tamam tareefein Allah ke liye...', 
         'Nigaah sajday ki jagah par rakhein.', 
         'Nigaah sajday ki jagah par rakhein.', 0, 'salah'),
        
        (5, 'Ruku', 'Bowing', 'سُبْحَانَ رَبِّيَ الْعَظِيمِ', 'Paak hai mera Rab azmat wala', 
         'Jhuk kar hatho se ghutno ko pakar lein, pith seedhi rakhein.', 
         'Thora sa jhukein ke hath ghutno tak pahunch jayein, ungliyan band rakhein.', 1, 'salah'),
        
        (6, 'Qauma (Tasmee & Tahmeed)', 'Standing after Ruku', 'سَمِعَ اللَّهُ لِمَنْ حَمِدَهُ. رَبَّنَا لَكَ الْحَمْدُ', 'Allah ne sun li jis ne uski tareef ki. Ae hamare Rab tere liye hi tareef hai.', 
         'Seedhay kharray ho jayein hath latka kar.', 
         'Seedhay kharray ho jayein.', 0, 'salah'),
        
        (7, 'Sajdah', 'Prostration', 'سُبْحَانَ رَبِّيَ الْأَعْلَى', 'Paak hai mera Rab bulandi wala', 
         'Zameen par pehle ghutnay, phir hath, phir naak aur peshani rakhein. Pehlu khulay rakhein.', 
         'Simat kar sajda karein, pet ko rano se mila dein aur hath zameen par bicha dein.', 1, 'salah'),
        
        (8, 'Jalsa', 'Sitting between Sajdahs', 'رَبِّ اغْفِرْ لِي', 'Ae mere Rab mujhe muaf farma', 
         'Baayein (Left) paon par baithein aur daya (Right) paon kharra rakhein.', 
         'Dono paon seedhi taraf nikal kar zameen par baithein (Tawarruk).', 1, 'salah'),
        
        (9, 'Tashahhud (Attahiyat)', 'Sitting for Testimony', 'التَّحِيَّاتُ لِلَّهِ وَالصَّلَوَاتُ وَالطَّيِّبَاتُ...', 'Tamam qauli, badni aur maali ibadatein Allah ke liye hain...', 
         'Attahiyat parhte hue Shahadat ki ungli se ishara karein.', 
         'Hath rano par rakhein aur ungliyan band rakhein.', 1, 'salah'),
        
        (10, 'Durood-e-Ibrahim', 'Salutations on Prophet', 'اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ وَعَلَى آلِ مُحَمَّدٍ...', 'Ae Allah! Rehmat nazil farma Muhammad (SAW) par...', 
         'Baithein rahein aur durood parhein.', 
         'Baithein rahein aur durood parhein.', 0, 'salah'),
        
        (11, 'Dua-e-Maasura', 'Final Supplication', 'رَبِّ اجْعَلْنِي مُقِيمَ الصَّلَاةِ وَمِنْ ذُرِّيَّتِي...', 'Ae mere Rab! Mujhe aur meri aulad ko namaz qayam karne wala bana...', 
         'Dua parhein.', 
         'Dua parhein.', 0, 'salah'),
        
        (12, 'Salam', 'Ending Prayer', 'السَّلامُ عَلَيْكُمْ وَرَحْمَةُ اللَّهِ', 'Tum par salamti ho aur Allah ki rehmat', 
         'Pehle daayein (Right) aur phir baayein (Left) kandhay ki taraf mun pherien.', 
         'Pehle daayein aur phir baayein kandhay ki taraf mun pherien.', 0, 'salah')
    ]
    
    cursor.executemany("""
        INSERT INTO namaz_steps (step_number, step_name_urdu, step_name_english, arabic_text, urdu_translation, description_mard, description_aurat, has_difference, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, steps)
    
    conn.commit()
    conn.close()
    print("[Success] Complete Namaz data seeded successfully!")

if __name__ == "__main__":
    seed_complete_namaz()
