import sqlite3
import re
import json

def migrate_surah_data():
    db_path = 'data/quran.db'
    sql_file_path = 'python/surah_values.sql'
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"[Migration] Reading {sql_file_path}...")
    
    with open(sql_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract values from INSERT statement
    # This is a bit complex due to multi-line values and quotes
    # We will look for the pattern (id, 'name', 'urduName', ...)
    pattern = re.compile(r'\((\d+),\s*\'(.*?)\',\s*\'(.*?)\',\s*\'(.*?)\',\s*(\d+),\s*(\d+),\s*\'(.*?)\',\s*\'(.*?)\',\s*\'(.*?)\'\)', re.DOTALL)
    
    matches = pattern.findall(content)
    
    print(f"[Migration] Found {len(matches)} surahs in SQL file.")
    
    count = 0
    for match in matches:
        s_id, name, urdu_name, r_type, r_order, a_count, background, context, themes = match
        
        # Clean up strings (removing escaped single quotes if any)
        background = background.replace("''", "'")
        context = context.replace("''", "'")
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO surah_info_extended 
                (surah_number, surah_name_arabic, surah_name_urdu, revelation_place, revelation_order, total_verses, shaane_nuzool_urdu, shaane_nuzool_short, key_themes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (int(s_id), name, urdu_name, r_type, int(r_order), int(a_count), background, context, themes))
            count += 1
        except Exception as e:
            print(f"[Error] Failed to insert surah {s_id}: {e}")
            
    conn.commit()
    conn.close()
    print(f"[Migration] Successfully migrated {count} surahs to surah_info_extended!")

if __name__ == "__main__":
    migrate_surah_data()
