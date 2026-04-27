from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from models import Music, MusicCreate, MusicUpdate
from database import get_db_connection

router = APIRouter()

@router.post("/", response_model=Music)
def create_music(music: MusicCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO music (title, artist, album, cover_url) VALUES (?, ?, ?, ?)",
        (music.title, music.artist, music.album, music.cover_url)
    )
    conn.commit()
    music_id = cursor.lastrowid
    conn.close()
    return {
        "id": music_id,
        "title": music.title,
        "artist": music.artist,
        "album": music.album,
        "cover_url": music.cover_url
    }

@router.get("/", response_model=List[Music])
def get_all_music():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music")
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": row[0],
            "title": row[1],
            "artist": row[2],
            "album": row[3],
            "cover_url": row[4]
        }
        for row in rows
    ]

@router.get("/{music_id}", response_model=Music)
def get_music(music_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Music not found")
    return {
        "id": row[0],
        "title": row[1],
        "artist": row[2],
        "album": row[3],
        "cover_url": row[4]
    }

@router.put("/{music_id}", response_model=Music)
def update_music(music_id: int, music: MusicUpdate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    update_fields = []
    update_values = []
    
    if music.title is not None:
        update_fields.append("title = ?")
        update_values.append(music.title)
    if music.artist is not None:
        update_fields.append("artist = ?")
        update_values.append(music.artist)
    if music.album is not None:
        update_fields.append("album = ?")
        update_values.append(music.album)
    if music.cover_url is not None:
        update_fields.append("cover_url = ?")
        update_values.append(music.cover_url)
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    update_values.append(music_id)
    cursor.execute(f"UPDATE music SET {', '.join(update_fields)} WHERE id = ?", update_values)
    conn.commit()
    
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row is None:
        raise HTTPException(status_code=404, detail="Music not found")
    
    return {
        "id": row[0],
        "title": row[1],
        "artist": row[2],
        "album": row[3],
        "cover_url": row[4]
    }

@router.delete("/{music_id}")
def delete_music(music_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Music not found")
    
    cursor.execute("DELETE FROM music WHERE id = ?", (music_id,))
    conn.commit()
    conn.close()
    return {"message": "Music deleted successfully"}

@router.get("/search/", response_model=List[Music])
def search_music(keyword: str = Query(..., min_length=1)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM music WHERE title LIKE ? OR artist LIKE ?",
        (f"%{keyword}%", f"%{keyword}%")
    )
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": row[0],
            "title": row[1],
            "artist": row[2],
            "album": row[3],
            "cover_url": row[4]
        }
        for row in rows
    ]
