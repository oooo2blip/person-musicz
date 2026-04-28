from fastapi import APIRouter, HTTPException, Query, Depends, UploadFile, File
from typing import List, Optional
from models import Music, MusicCreate, MusicUpdate
from database import get_db_connection, adapt_list
from routers.auth import get_current_user
from datetime import datetime
import json

router = APIRouter()

def parse_tags(tags_str):
    if tags_str is None:
        return []
    if isinstance(tags_str, list):
        return tags_str
    try:
        return json.loads(tags_str)
    except:
        return []

@router.post("/", response_model=Music)
def create_music(music: MusicCreate, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.now()
    
    tags_json = adapt_list(music.tags) if music.tags else None
    
    cursor.execute(
        "INSERT INTO music (title, artist, album, cover_url, rating, tags, user_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (music.title, music.artist, music.album, music.cover_url, music.rating, tags_json, current_user["id"], created_at)
    )
    conn.commit()
    music_id = cursor.lastrowid
    
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    conn.close()
    
    return {
        "id": row[0],
        "title": row[1],
        "artist": row[2],
        "album": row[3],
        "cover_url": row[4],
        "rating": row[5],
        "tags": parse_tags(row[6]),
        "user_id": row[7],
        "created_at": row[8]
    }

@router.get("/", response_model=List[Music])
def get_all_music(
    sort_by: Optional[str] = Query(None, enum=["created_at", "rating", "title"]),
    sort_order: Optional[str] = Query("desc", enum=["asc", "desc"]),
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM music WHERE user_id = ?"
    params = [current_user["id"]]
    
    if sort_by:
        order = "ASC" if sort_order == "asc" else "DESC"
        if sort_by == "rating":
            query += f" ORDER BY CASE WHEN rating IS NULL THEN 1 ELSE 0 END, rating {order}, created_at DESC"
        elif sort_by == "title":
            query += f" ORDER BY title {order}"
        else:
            query += f" ORDER BY created_at {order}"
    else:
        query += " ORDER BY created_at DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {
            "id": row[0],
            "title": row[1],
            "artist": row[2],
            "album": row[3],
            "cover_url": row[4],
            "rating": row[5],
            "tags": parse_tags(row[6]),
            "user_id": row[7],
            "created_at": row[8]
        }
        for row in rows
    ]

@router.get("/{music_id}", response_model=Music)
def get_music(music_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    row = cursor.fetchone()
    conn.close()
    
    if row is None:
        raise HTTPException(status_code=404, detail="Music not found")
    return {
        "id": row[0],
        "title": row[1],
        "artist": row[2],
        "album": row[3],
        "cover_url": row[4],
        "rating": row[5],
        "tags": parse_tags(row[6]),
        "user_id": row[7],
        "created_at": row[8]
    }

@router.put("/{music_id}", response_model=Music)
def update_music(music_id: int, music: MusicUpdate, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Music not found")
    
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
    if music.rating is not None:
        update_fields.append("rating = ?")
        update_values.append(music.rating)
    if music.tags is not None:
        update_fields.append("tags = ?")
        update_values.append(adapt_list(music.tags))
    
    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    update_values.append(music_id)
    update_values.append(current_user["id"])
    cursor.execute(f"UPDATE music SET {', '.join(update_fields)} WHERE id = ? AND user_id = ?", update_values)
    conn.commit()
    
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    conn.close()
    
    return {
        "id": row[0],
        "title": row[1],
        "artist": row[2],
        "album": row[3],
        "cover_url": row[4],
        "rating": row[5],
        "tags": parse_tags(row[6]),
        "user_id": row[7],
        "created_at": row[8]
    }

@router.delete("/{music_id}")
def delete_music(music_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    row = cursor.fetchone()
    
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Music not found")
    
    cursor.execute("DELETE FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    conn.commit()
    conn.close()
    return {"message": "Music deleted successfully"}

@router.get("/search/", response_model=List[Music])
def search_music(
    keyword: str = Query(..., min_length=1),
    sort_by: Optional[str] = Query(None, enum=["created_at", "rating", "title"]),
    sort_order: Optional[str] = Query("desc", enum=["asc", "desc"]),
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM music WHERE user_id = ? AND (title LIKE ? OR artist LIKE ?)"
    params = [current_user["id"], f"%{keyword}%", f"%{keyword}%"]
    
    if sort_by:
        order = "ASC" if sort_order == "asc" else "DESC"
        if sort_by == "rating":
            query += f" ORDER BY CASE WHEN rating IS NULL THEN 1 ELSE 0 END, rating {order}, created_at DESC"
        elif sort_by == "title":
            query += f" ORDER BY title {order}"
        else:
            query += f" ORDER BY created_at {order}"
    else:
        query += " ORDER BY created_at DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [
        {
            "id": row[0],
            "title": row[1],
            "artist": row[2],
            "album": row[3],
            "cover_url": row[4],
            "rating": row[5],
            "tags": parse_tags(row[6]),
            "user_id": row[7],
            "created_at": row[8]
        }
        for row in rows
    ]

@router.get("/stats/")
def get_stats(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM music WHERE user_id = ?", (current_user["id"],))
    total_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT AVG(rating) FROM music WHERE user_id = ? AND rating IS NOT NULL", (current_user["id"],))
    avg_rating_row = cursor.fetchone()
    avg_rating = avg_rating_row[0] if avg_rating_row[0] is not None else 0
    
    cursor.execute("SELECT tags FROM music WHERE user_id = ? AND tags IS NOT NULL", (current_user["id"],))
    tag_rows = cursor.fetchall()
    conn.close()
    
    tag_counts = {}
    for row in tag_rows:
        tags = parse_tags(row[0])
        for tag in tags:
            if tag:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
    
    sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    top_tags = [{"tag": tag, "count": count} for tag, count in sorted_tags]
    
    return {
        "total_count": total_count,
        "average_rating": round(avg_rating, 2) if avg_rating else 0,
        "top_tags": top_tags
    }

@router.get("/export/")
def export_music(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE user_id = ? ORDER BY created_at DESC", (current_user["id"],))
    rows = cursor.fetchall()
    conn.close()
    
    music_list = [
        {
            "title": row[1],
            "artist": row[2],
            "album": row[3],
            "cover_url": row[4],
            "rating": row[5],
            "tags": parse_tags(row[6])
        }
        for row in rows
    ]
    
    return {
        "exported_at": datetime.now().isoformat(),
        "total_count": len(music_list),
        "music_list": music_list
    }

@router.post("/import/")
def import_music(
    file: UploadFile = File(...),
    mode: str = Query("merge", enum=["merge", "overwrite"]),
    current_user: dict = Depends(get_current_user)
):
    try:
        contents = file.file.read()
        data = json.loads(contents.decode('utf-8'))
        
        music_list = data.get("music_list", [])
        if not music_list:
            raise HTTPException(status_code=400, detail="无效的 JSON 格式：缺少 music_list")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if mode == "overwrite":
            cursor.execute("DELETE FROM music WHERE user_id = ?", (current_user["id"],))
        
        imported_count = 0
        for item in music_list:
            tags = item.get("tags", [])
            tags_json = adapt_list(tags) if tags else None
            
            cursor.execute(
                "INSERT INTO music (title, artist, album, cover_url, rating, tags, user_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    item.get("title"),
                    item.get("artist"),
                    item.get("album"),
                    item.get("cover_url"),
                    item.get("rating"),
                    tags_json,
                    current_user["id"],
                    datetime.now()
                )
            )
            imported_count += 1
        
        conn.commit()
        conn.close()
        
        return {
            "message": f"成功导入 {imported_count} 条音乐",
            "imported_count": imported_count,
            "mode": mode
        }
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="无效的 JSON 文件")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")
