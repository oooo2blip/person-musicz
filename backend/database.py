import sqlite3
import json
from pathlib import Path
from datetime import datetime

DATABASE_PATH = Path(__file__).parent / "music_collection.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def adapt_list(lst):
    return json.dumps(lst, ensure_ascii=False)

def convert_list(s):
    return json.loads(s)

def adapt_datetime(dt):
    return dt.isoformat()

def convert_datetime(s):
    return datetime.fromisoformat(s)

sqlite3.register_adapter(list, adapt_list)
sqlite3.register_converter("LIST", convert_list)
sqlite3.register_adapter(datetime, adapt_datetime)
sqlite3.register_converter("DATETIME", convert_datetime)

def migrate_tags():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id, tags, user_id FROM music WHERE tags IS NOT NULL AND tags != '[]'")
        rows = cursor.fetchall()
        
        for row in rows:
            music_id = row[0]
            tags_json = row[1]
            user_id = row[2]
            
            try:
                tags = json.loads(tags_json) if tags_json else []
            except:
                continue
            
            for tag_name in tags:
                if not tag_name or not tag_name.strip():
                    continue
                tag_name = tag_name.strip()
                
                cursor.execute(
                    "SELECT id FROM tags WHERE name = ?",
                    (tag_name,)
                )
                tag_row = cursor.fetchone()
                
                if tag_row:
                    tag_id = tag_row[0]
                else:
                    cursor.execute(
                        "INSERT INTO tags (name, created_at) VALUES (?, ?)",
                        (tag_name, datetime.now())
                    )
                    tag_id = cursor.lastrowid
                
                try:
                    cursor.execute(
                        "INSERT INTO music_tags (music_id, tag_id) VALUES (?, ?)",
                        (music_id, tag_id)
                    )
                except sqlite3.IntegrityError:
                    pass
        
        conn.commit()
    except Exception as e:
        print(f"Tag migration error: {e}")
        conn.rollback()
    finally:
        conn.close()

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS music (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            album TEXT,
            cover_url TEXT,
            rating INTEGER,
            tags LIST,
            user_id INTEGER NOT NULL,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
            play_count INTEGER DEFAULT 0,
            last_played_at DATETIME,
            favorite INTEGER DEFAULT 0,
            comment TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS music_tags (
            music_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            PRIMARY KEY (music_id, tag_id),
            FOREIGN KEY (music_id) REFERENCES music (id) ON DELETE CASCADE,
            FOREIGN KEY (tag_id) REFERENCES tags (id) ON DELETE CASCADE
        )
    ''')
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN rating INTEGER")
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN tags LIST")
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN user_id INTEGER")
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN created_at DATETIME")
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN play_count INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN last_played_at DATETIME")
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN favorite INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute("ALTER TABLE music ADD COLUMN comment TEXT")
    except sqlite3.OperationalError:
        pass
    
    conn.commit()
    
    migrate_tags()
    
    conn.close()

def get_music_tags(cursor, music_id):
    cursor.execute('''
        SELECT t.id, t.name 
        FROM tags t
        JOIN music_tags mt ON t.id = mt.tag_id
        WHERE mt.music_id = ?
        ORDER BY t.name
    ''', (music_id,))
    return [{"id": row[0], "name": row[1]} for row in cursor.fetchall()]

def get_music_tag_names(cursor, music_id):
    tags = get_music_tags(cursor, music_id)
    return [tag["name"] for tag in tags]

def update_music_tags(cursor, music_id, tag_names):
    cursor.execute("DELETE FROM music_tags WHERE music_id = ?", (music_id,))
    
    if not tag_names:
        return
    
    for tag_name in tag_names:
        if not tag_name or not tag_name.strip():
            continue
        tag_name = tag_name.strip()
        
        cursor.execute("SELECT id FROM tags WHERE name = ?", (tag_name,))
        tag_row = cursor.fetchone()
        
        if tag_row:
            tag_id = tag_row[0]
        else:
            cursor.execute(
                "INSERT INTO tags (name, created_at) VALUES (?, ?)",
                (tag_name, datetime.now())
            )
            tag_id = cursor.lastrowid
        
        try:
            cursor.execute(
                "INSERT INTO music_tags (music_id, tag_id) VALUES (?, ?)",
                (music_id, tag_id)
            )
        except sqlite3.IntegrityError:
            pass
