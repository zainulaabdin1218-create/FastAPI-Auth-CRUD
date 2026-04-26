from fastapi import APIRouter, HTTPException, status
from app.main import cursor, conn, Post
from fastapi import Depends
from app.authorize.dependencies import get_current_user

router = APIRouter()

@router.put("/posts/{id}")
def update_post(id: int, post: Post, user: str = Depends(get_current_user)):

    cursor.execute("SELECT * FROM posts WHERE id = %s", (id,))
    db_post = cursor.fetchone()

    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    # assuming dict cursor
    if db_post["user_email"] != user:
        raise HTTPException(status_code=403, detail="Not authorized")

    cursor.execute(
        """
        UPDATE posts
        SET title = %s, content = %s
        WHERE id = %s
        RETURNING *;
        """,
        (post.title, post.content, id)
    )

    updated_post = cursor.fetchone()
    conn.commit()

    return updated_post