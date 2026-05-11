import sqlite3

def seed_janaza_complete_info():
    db_path = 'data/quran.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Janaza ka Tareeqa (4 Takbeers)
    janaza_steps = [
        (1, 'Pehli Takbeer (Sana)', 'First Takbeer', 'سُبْحَانَكَ اللَّهُمَّ وَبِحَمْدِكَ...', 'Paak hai Tu ae Allah...', 
         'Hath kaano tak utha kar Allah-u-Akbar kahein aur hath bandh lein, phir Sana parhein.', 
         'Hath kandho tak utha kar Allah-u-Akbar kahein aur hath bandh lein, phir Sana parhein.', 0, 'janaza_method'),
        
        (2, 'Doosri Takbeer (Durood)', 'Second Takbeer', 'اللَّهُمَّ صَلِّ عَلَى مُحَمَّدٍ...', 'Ae Allah! Rehmat nazil farma...', 
         'Bina hath uthaye Allah-u-Akbar kahein aur Durood-e-Ibrahim parhein.', 
         'Bina hath uthaye Allah-u-Akbar kahein aur Durood-e-Ibrahim parhein.', 0, 'janaza_method'),
        
        (3, 'Teesri Takbeer (Dua)', 'Third Takbeer', 'اللَّهُمَّ اغْفِرْ لِحَيِّنَا...', 'Ae Allah! Hamare zindo aur mauto ko muaf farma...', 
         'Bina hath uthaye Allah-u-Akbar kahein aur Janaza ki dua (Baligh ya Nabaligh) parhein.', 
         'Bina hath uthaye Allah-u-Akbar kahein aur Janaza ki dua parhein.', 0, 'janaza_method'),
        
        (4, 'Chauthi Takbeer (Salam)', 'Fourth Takbeer', 'السَّلامُ عَلَيْكُمْ وَرَحْمَةُ اللَّهِ', 'Tum par salamti ho...', 
         'Allah-u-Akbar keh kar dono taraf salam pher dein aur hath chor dein.', 
         'Allah-u-Akbar keh kar dono taraf salam pher dein aur hath chor dein.', 0, 'janaza_method')
    ]
    
    cursor.executemany("""
        INSERT INTO namaz_steps (step_number, step_name_urdu, step_name_english, arabic_text, urdu_translation, description_mard, description_aurat, has_difference, category)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, janaza_steps)
    
    # 2. Janaza ki Fazeelat aur Wali ka Masla (in duas table with special keys)
    extra_info = [
        ('janaza_fazeelat', 'نمازِ جنازہ کی فضیلت', 'Virtues of Funeral Prayer', 
         'من شهد الجنازة حتى يصلى عليها فله قيراط', 
         'جو شخص جنازے میں شریک ہو یہاں تک کہ نماز پڑھ لی جائے، اسے ایک قیراط (احد پہاڑ کے برابر) ثواب ملتا ہے۔ (بخاری و مسلم)', 
         'جنازے میں شرکت کرنا مسلمان کا دوسرے مسلمان پر حق ہے۔', 'janaza'),
        
        ('janaza_wali', 'جنازہ کون پڑھائے؟ (ولی کا حق)', 'Who should lead the prayer?', 
         'Rishtedar ka Haq', 
         'نمازِ جنازہ پڑھانے کا سب سے پہلا حق "ولی" (قریبی رشتہ دار) کا ہے، اگر وہ شرعی طور پر امامت کے قابل ہو۔ اس کے بعد وقت کا حاکم یا محلے کا امام۔', 
         'اگر ولی موجود ہو تو اس کی اجازت کے بغیر دوسرا جنازہ نہیں پڑھا سکتا۔ (فتاویٰ عالمگیری)', 'janaza')
    ]
    
    cursor.executemany("""
        INSERT INTO duas (dua_key, title_urdu, title_english, arabic_text, urdu_translation, notes, category)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, extra_info)
    
    conn.commit()
    conn.close()
    print("[Success] Janaza procedure, virtues, and Wali info added!")

if __name__ == "__main__":
    seed_janaza_complete_info()
