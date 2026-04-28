from fastapi import APIRouter, HTTPException, Query, Depends, UploadFile, File
from typing import List, Optional
from models import Music, MusicCreate, MusicUpdate, PaginatedMusic, Analytics, Tag, TagStats, RatingStats, MonthlyTrend, PlayTopItem
from database import get_db_connection, adapt_list, update_music_tags, get_music_tag_names
from routers.auth import get_current_user
from datetime import datetime, date
import json
import math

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

def row_to_music_dict(row, cursor=None, music_id=None):
    if cursor and music_id:
        tags = get_music_tag_names(cursor, music_id)
    else:
        tags = parse_tags(row['tags']) if 'tags' in row.keys() and row['tags'] is not None else []
    
    favorite = bool(row['favorite']) if 'favorite' in row.keys() and row['favorite'] is not None else False
    play_count = row['play_count'] if 'play_count' in row.keys() and row['play_count'] is not None else 0
    last_played_at = row['last_played_at'] if 'last_played_at' in row.keys() else None
    comment = row['comment'] if 'comment' in row.keys() else None
    
    return {
        "id": row['id'],
        "title": row['title'],
        "artist": row['artist'],
        "album": row['album'],
        "cover_url": row['cover_url'],
        "rating": row['rating'],
        "tags": tags,
        "user_id": row['user_id'],
        "created_at": row['created_at'],
        "play_count": play_count,
        "last_played_at": last_played_at,
        "favorite": favorite,
        "comment": comment
    }

def build_filter_query(params, current_user_id):
    conditions = ["m.user_id = ?"]
    query_params = [current_user_id]
    
    if params.get("tags"):
        tag_names = params["tags"]
        tag_placeholders = ",".join(["?" for _ in tag_names])
        conditions.append(f'''
            m.id IN (
                SELECT mt.music_id 
                FROM music_tags mt 
                JOIN tags t ON mt.tag_id = t.id 
                WHERE t.name IN ({tag_placeholders})
                GROUP BY mt.music_id 
                HAVING COUNT(DISTINCT t.name) = {len(tag_names)}
            )
        ''')
        query_params.extend(tag_names)
    
    if params.get("min_rating") is not None:
        conditions.append("m.rating >= ?")
        query_params.append(params["min_rating"])
    
    if params.get("max_rating") is not None:
        conditions.append("m.rating <= ?")
        query_params.append(params["max_rating"])
    
    if params.get("favorite") is not None:
        conditions.append("m.favorite = ?")
        query_params.append(1 if params["favorite"] else 0)
    
    if params.get("start_date"):
        conditions.append("DATE(m.created_at) >= DATE(?)")
        query_params.append(params["start_date"])
    
    if params.get("end_date"):
        conditions.append("DATE(m.created_at) <= DATE(?)")
        query_params.append(params["end_date"])
    
    if params.get("keyword"):
        conditions.append("(m.title LIKE ? OR m.artist LIKE ?)")
        keyword_param = f"%{params['keyword']}%"
        query_params.append(keyword_param)
        query_params.append(keyword_param)
    
    return conditions, query_params

@router.post("/", response_model=Music)
def create_music(music: MusicCreate, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    created_at = datetime.now()
    
    tags_json = adapt_list(music.tags) if music.tags else None
    
    cursor.execute(
        """INSERT INTO music 
           (title, artist, album, cover_url, rating, tags, user_id, created_at, play_count, favorite, comment) 
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?)""",
        (music.title, music.artist, music.album, music.cover_url, music.rating, tags_json, 
         current_user["id"], created_at, music.comment)
    )
    conn.commit()
    music_id = cursor.lastrowid
    
    if music.tags:
        update_music_tags(cursor, music_id, music.tags)
        conn.commit()
    
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    result = row_to_music_dict(row, cursor, music_id)
    conn.close()
    
    return result

@router.get("/", response_model=List[Music])
def get_all_music(
    sort_by: Optional[str] = Query(None, enum=["created_at", "rating", "title", "play_count"]),
    sort_order: Optional[str] = Query("desc", enum=["asc", "desc"]),
    tags: Optional[List[str]] = Query(None),
    min_rating: Optional[int] = Query(None, ge=1, le=5),
    max_rating: Optional[int] = Query(None, ge=1, le=5),
    favorite: Optional[bool] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    filter_params = {
        "tags": tags,
        "min_rating": min_rating,
        "max_rating": max_rating,
        "favorite": favorite,
        "start_date": start_date,
        "end_date": end_date,
        "keyword": keyword
    }
    
    conditions, query_params = build_filter_query(filter_params, current_user["id"])
    
    query = f"SELECT m.* FROM music m WHERE {' AND '.join(conditions)}"
    
    if sort_by:
        order = "ASC" if sort_order == "asc" else "DESC"
        if sort_by == "rating":
            query += f" ORDER BY CASE WHEN m.rating IS NULL THEN 1 ELSE 0 END, m.rating {order}, m.created_at DESC"
        elif sort_by == "title":
            query += f" ORDER BY m.title {order}"
        elif sort_by == "play_count":
            query += f" ORDER BY m.play_count {order}, m.created_at DESC"
        else:
            query += f" ORDER BY m.created_at {order}"
    else:
        query += " ORDER BY m.created_at DESC"
    
    cursor.execute(query, query_params)
    rows = cursor.fetchall()
    
    result = []
    for row in rows:
        result.append(row_to_music_dict(row, cursor, row[0]))
    
    conn.close()
    return result

@router.get("/paginated/", response_model=PaginatedMusic)
def get_paginated_music(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: Optional[str] = Query(None, enum=["created_at", "rating", "title", "play_count"]),
    sort_order: Optional[str] = Query("desc", enum=["asc", "desc"]),
    tags: Optional[List[str]] = Query(None),
    min_rating: Optional[int] = Query(None, ge=1, le=5),
    max_rating: Optional[int] = Query(None, ge=1, le=5),
    favorite: Optional[bool] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    filter_params = {
        "tags": tags,
        "min_rating": min_rating,
        "max_rating": max_rating,
        "favorite": favorite,
        "start_date": start_date,
        "end_date": end_date,
        "keyword": keyword
    }
    
    conditions, query_params = build_filter_query(filter_params, current_user["id"])
    
    count_query = f"SELECT COUNT(*) FROM music m WHERE {' AND '.join(conditions)}"
    cursor.execute(count_query, query_params)
    total = cursor.fetchone()[0]
    
    base_query = f"SELECT m.* FROM music m WHERE {' AND '.join(conditions)}"
    
    if sort_by:
        order = "ASC" if sort_order == "asc" else "DESC"
        if sort_by == "rating":
            base_query += f" ORDER BY CASE WHEN m.rating IS NULL THEN 1 ELSE 0 END, m.rating {order}, m.created_at DESC"
        elif sort_by == "title":
            base_query += f" ORDER BY m.title {order}"
        elif sort_by == "play_count":
            base_query += f" ORDER BY m.play_count {order}, m.created_at DESC"
        else:
            base_query += f" ORDER BY m.created_at {order}"
    else:
        base_query += " ORDER BY m.created_at DESC"
    
    offset = (page - 1) * page_size
    paginated_query = base_query + f" LIMIT {page_size} OFFSET {offset}"
    
    cursor.execute(paginated_query, query_params)
    rows = cursor.fetchall()
    
    items = []
    for row in rows:
        items.append(row_to_music_dict(row, cursor, row[0]))
    
    conn.close()
    
    total_pages = math.ceil(total / page_size) if total > 0 else 0
    
    return PaginatedMusic(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )

@router.get("/{music_id}", response_model=Music)
def get_music(music_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    row = cursor.fetchone()
    
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Music not found")
    
    result = row_to_music_dict(row, cursor, music_id)
    conn.close()
    return result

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
    if music.favorite is not None:
        update_fields.append("favorite = ?")
        update_values.append(1 if music.favorite else 0)
    if music.comment is not None:
        update_fields.append("comment = ?")
        update_values.append(music.comment)
    
    if music.tags is not None:
        update_fields.append("tags = ?")
        update_values.append(adapt_list(music.tags))
    
    if not update_fields and music.tags is None:
        conn.close()
        raise HTTPException(status_code=400, detail="No fields to update")
    
    if update_fields:
        update_values.append(music_id)
        update_values.append(current_user["id"])
        cursor.execute(f"UPDATE music SET {', '.join(update_fields)} WHERE id = ? AND user_id = ?", update_values)
        conn.commit()
    
    if music.tags is not None:
        update_music_tags(cursor, music_id, music.tags)
        conn.commit()
    
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    result = row_to_music_dict(row, cursor, music_id)
    conn.close()
    
    return result

@router.post("/{music_id}/play", response_model=Music)
def play_music(music_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    row = cursor.fetchone()
    
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Music not found")
    
    current_play_count = row['play_count'] if row['play_count'] is not None else 0
    new_play_count = current_play_count + 1
    now = datetime.now()
    
    cursor.execute(
        "UPDATE music SET play_count = ?, last_played_at = ? WHERE id = ? AND user_id = ?",
        (new_play_count, now, music_id, current_user["id"])
    )
    conn.commit()
    
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    result = row_to_music_dict(row, cursor, music_id)
    conn.close()
    
    return result

@router.post("/{music_id}/favorite", response_model=Music)
def toggle_favorite(music_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    row = cursor.fetchone()
    
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Music not found")
    
    current_favorite = bool(row['favorite']) if row['favorite'] is not None else False
    new_favorite = not current_favorite
    
    cursor.execute(
        "UPDATE music SET favorite = ? WHERE id = ? AND user_id = ?",
        (1 if new_favorite else 0, music_id, current_user["id"])
    )
    conn.commit()
    
    cursor.execute("SELECT * FROM music WHERE id = ?", (music_id,))
    row = cursor.fetchone()
    result = row_to_music_dict(row, cursor, music_id)
    conn.close()
    
    return result

@router.delete("/{music_id}")
def delete_music(music_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE id = ? AND user_id = ?", (music_id, current_user["id"]))
    row = cursor.fetchone()
    
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Music not found")
    
    cursor.execute("DELETE FROM music_tags WHERE music_id = ?", (music_id,))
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
    
    query = "SELECT m.* FROM music m WHERE m.user_id = ? AND (m.title LIKE ? OR m.artist LIKE ?)"
    params = [current_user["id"], f"%{keyword}%", f"%{keyword}%"]
    
    if sort_by:
        order = "ASC" if sort_order == "asc" else "DESC"
        if sort_by == "rating":
            query += f" ORDER BY CASE WHEN m.rating IS NULL THEN 1 ELSE 0 END, m.rating {order}, m.created_at DESC"
        elif sort_by == "title":
            query += f" ORDER BY m.title {order}"
        else:
            query += f" ORDER BY m.created_at {order}"
    else:
        query += " ORDER BY m.created_at DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    result = []
    for row in rows:
        result.append(row_to_music_dict(row, cursor, row[0]))
    
    conn.close()
    return result

@router.get("/tags/all/", response_model=List[Tag])
def get_all_tags(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT DISTINCT t.id, t.name, t.created_at
        FROM tags t
        JOIN music_tags mt ON t.id = mt.tag_id
        JOIN music m ON mt.music_id = m.id
        WHERE m.user_id = ?
        ORDER BY t.name
    ''', (current_user["id"],))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [{"id": row[0], "name": row[1], "created_at": row[2]} for row in rows]

@router.get("/stats/")
def get_stats(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM music WHERE user_id = ?", (current_user["id"],))
    total_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM music WHERE user_id = ? AND favorite = 1", (current_user["id"],))
    favorite_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT AVG(rating) FROM music WHERE user_id = ? AND rating IS NOT NULL", (current_user["id"],))
    avg_rating_row = cursor.fetchone()
    avg_rating = avg_rating_row[0] if avg_rating_row[0] is not None else 0
    
    cursor.execute('''
        SELECT t.name, COUNT(mt.music_id) as tag_count
        FROM tags t
        JOIN music_tags mt ON t.id = mt.tag_id
        JOIN music m ON mt.music_id = m.id
        WHERE m.user_id = ?
        GROUP BY t.id, t.name
        ORDER BY tag_count DESC
        LIMIT 3
    ''', (current_user["id"],))
    
    tag_rows = cursor.fetchall()
    conn.close()
    
    top_tags = [{"tag": row[0], "count": row[1]} for row in tag_rows]
    
    return {
        "total_count": total_count,
        "favorite_count": favorite_count,
        "average_rating": round(avg_rating, 2) if avg_rating else 0,
        "top_tags": top_tags
    }

@router.get("/analytics/", response_model=Analytics)
def get_analytics(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM music WHERE user_id = ?", (current_user["id"],))
    total_music = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM music WHERE user_id = ? AND favorite = 1", (current_user["id"],))
    total_favorites = cursor.fetchone()[0]
    
    cursor.execute("SELECT AVG(rating) FROM music WHERE user_id = ? AND rating IS NOT NULL", (current_user["id"],))
    avg_rating_row = cursor.fetchone()
    avg_rating = avg_rating_row[0] if avg_rating_row[0] is not None else 0
    
    cursor.execute('''
        SELECT t.name, COUNT(mt.music_id) as tag_count
        FROM tags t
        JOIN music_tags mt ON t.id = mt.tag_id
        JOIN music m ON mt.music_id = m.id
        WHERE m.user_id = ?
        GROUP BY t.id, t.name
        ORDER BY tag_count DESC, t.name
    ''', (current_user["id"],))
    
    tag_rows = cursor.fetchall()
    tag_stats = [{"name": row[0], "count": row[1]} for row in tag_rows]
    
    cursor.execute('''
        SELECT rating, COUNT(*) as count
        FROM music
        WHERE user_id = ? AND rating IS NOT NULL
        GROUP BY rating
        ORDER BY rating
    ''', (current_user["id"],))
    
    rating_rows = cursor.fetchall()
    rating_distribution = [{"rating": row[0], "count": row[1]} for row in rating_rows]
    
    cursor.execute('''
        SELECT strftime('%Y-%m', created_at) as month, COUNT(*) as count
        FROM music
        WHERE user_id = ?
        GROUP BY strftime('%Y-%m', created_at)
        ORDER BY month
    ''', (current_user["id"],))
    
    trend_rows = cursor.fetchall()
    monthly_trend = [{"month": row[0], "count": row[1]} for row in trend_rows]
    
    cursor.execute('''
        SELECT id, title, artist, play_count
        FROM music
        WHERE user_id = ? AND play_count > 0
        ORDER BY play_count DESC, created_at DESC
        LIMIT 10
    ''', (current_user["id"],))
    
    play_rows = cursor.fetchall()
    play_top10 = [
        {"id": row[0], "title": row[1], "artist": row[2], "play_count": row[3]} 
        for row in play_rows
    ]
    
    conn.close()
    
    return Analytics(
        total_music=total_music,
        total_favorites=total_favorites,
        avg_rating=round(avg_rating, 2) if avg_rating else 0,
        tag_stats=tag_stats,
        rating_distribution=rating_distribution,
        monthly_trend=monthly_trend,
        play_top10=play_top10
    )

@router.get("/export/")
def export_music(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM music WHERE user_id = ? ORDER BY created_at DESC", (current_user["id"],))
    rows = cursor.fetchall()
    
    music_list = []
    for row in rows:
        music_dict = row_to_music_dict(row, cursor, row[0])
        music_list.append({
            "title": music_dict["title"],
            "artist": music_dict["artist"],
            "album": music_dict["album"],
            "cover_url": music_dict["cover_url"],
            "rating": music_dict["rating"],
            "tags": music_dict["tags"],
            "favorite": music_dict["favorite"],
            "comment": music_dict["comment"],
            "play_count": music_dict["play_count"]
        })
    
    conn.close()
    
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
            cursor.execute("DELETE FROM music_tags WHERE music_id IN (SELECT id FROM music WHERE user_id = ?)", (current_user["id"],))
            cursor.execute("DELETE FROM music WHERE user_id = ?", (current_user["id"],))
        
        imported_count = 0
        for item in music_list:
            tags = item.get("tags", [])
            tags_json = adapt_list(tags) if tags else None
            
            favorite = 1 if item.get("favorite", False) else 0
            play_count = item.get("play_count", 0)
            comment = item.get("comment")
            
            cursor.execute(
                """INSERT INTO music 
                   (title, artist, album, cover_url, rating, tags, user_id, created_at, play_count, favorite, comment) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    item.get("title"),
                    item.get("artist"),
                    item.get("album"),
                    item.get("cover_url"),
                    item.get("rating"),
                    tags_json,
                    current_user["id"],
                    datetime.now(),
                    play_count,
                    favorite,
                    comment
                )
            )
            music_id = cursor.lastrowid
            
            if tags:
                update_music_tags(cursor, music_id, tags)
            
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