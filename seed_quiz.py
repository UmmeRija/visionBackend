import sqlite3

def seed_quiz_questions():
    db_path = 'data/quran.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Pehle purane sawal clear karein taake duplicates na hon
    cursor.execute("DELETE FROM quiz_questions")
    
    questions = [
        # Quranic
        ('Quran Pak ki sab se bari Surah kaunsi hai?', 'Surah Baqarah', 'Surah Yaseen', 'Surah Fatiha', 'Surah Ikhlas', 'a', 'quranic', 'easy'),
        ('Quran Majeed mein kul kitni Surahs hain?', '112', '114', '110', '120', 'b', 'quranic', 'easy'),
        ('Quran Majeed ki sab se choti Surah kaunsi hai?', 'Surah Kausar', 'Surah Ikhlas', 'Surah Nas', 'Surah Falaq', 'a', 'quranic', 'easy'),
        
        # Shaane Nuzool
        ('Surah Al-Fatiha kahan nazil hui?', 'Madina', 'Makkah', 'Taif', 'Habsha', 'b', 'shaane_nuzool', 'medium'),
        ('Quran ki pehli wahyi kis ghar (cave) mein nazil hui?', 'Ghar-e-Soor', 'Ghar-e-Hira', 'Ghar-e-Uhud', 'Ghar-e-Khandaq', 'b', 'shaane_nuzool', 'easy'),
        
        # Seerat
        ('Huzoor (SAW) ki wiladat kis maheenay mein hui?', 'Ramzan', 'Shaban', 'Rabi-ul-Awwal', 'Muharram', 'c', 'seerat', 'easy'),
        ('Huzoor (SAW) ne Madina ki taraf hijrat kis saal ki?', '620 AD', '622 AD', '610 AD', '630 AD', 'b', 'seerat', 'medium'),
        
        # Fiqh
        ('Wuzu mein kul kitne faraiz hain?', '3', '4', '5', '6', 'b', 'fiqh', 'easy'),
        ('Namaz-e-Janaza mein kitni takbeerein hoti hain?', '3', '4', '5', '6', 'b', 'fiqh', 'medium'),
        
        # Islamic Ilm
        ('Sab se pehle Islam kis mard ne qabool kiya?', 'Hazrat Abu Bakr (RA)', 'Hazrat Umar (RA)', 'Hazrat Ali (RA)', 'Hazrat Usman (RA)', 'a', 'islamic_ilm', 'easy'),
        ('Zameen par sab se pehle kaunse Nabi tashreef laye?', 'Hazrat Ibrahim (AS)', 'Hazrat Adam (AS)', 'Hazrat Nooh (AS)', 'Hazrat Musa (AS)', 'b', 'islamic_ilm', 'easy')
    ]
    
    cursor.executemany("""
        INSERT INTO quiz_questions (question_urdu, option_a, option_b, option_c, option_d, correct_option, category, difficulty)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, questions)
    
    conn.commit()
    conn.close()
    print("[Success] Quiz questions seeded for all categories!")

if __name__ == "__main__":
    seed_quiz_questions()
