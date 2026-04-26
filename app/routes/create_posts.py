from fastapi import APIRouter, HTTPException, status
from app.main import cursor, conn, Post
from fastapi import Depends
from app.authorize.dependencies import get_current_user


router = APIRouter()

@router.post("/posts")
def create_posts(post: Post, user: str = Depends(get_current_user)):
    try:
        cursor.execute(
            """
            INSERT INTO posts (title, content, published, user_email)
            VALUES (%s, %s, %s, %s)
            RETURNING *;
            """,
            (post.title, post.content, post.published, user)
        )

        new_post = cursor.fetchone()
        conn.commit()

        return {
            "message": "Post created successfully",
            "data": new_post
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Post NOT created: {str(e)}"
        )