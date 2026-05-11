import sqlite3
import os

def fix_database():
    # Dono possible paths check karein
    paths = ['data/quran.db', 'python/data/quran.db']
    
    for db_path in paths:
        if not os.path.exists(db_path):
            continue
            
        print(f"[Fix] Checking database at: {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("PRAGMA table_info(user_sessions)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if columns and 'user_id' not in columns:
                print(f"[Fix] Adding 'user_id' column to 'user_sessions' in {db_path}...")
                cursor.execute("ALTER TABLE user_sessions ADD COLUMN user_id INTEGER DEFAULT 1")
                conn.commit()
                print("[Fix] Column added successfully!")
            elif not columns:
                print(f"[Fix] Table 'user_sessions' not found in {db_path}.")
            else:
                print(f"[Fix] Column 'user_id' already exists in {db_path}.")
                
        except Exception as e:
            print(f"[Error] Failed to fix {db_path}: {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    fix_database()
