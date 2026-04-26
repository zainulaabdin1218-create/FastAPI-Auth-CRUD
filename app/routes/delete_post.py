from fastapi import APIRouter, HTTPException, Depends
from app.main import cursor, conn
from app.authorize.dependencies import get_current_user

router = APIRouter()

@router.delete("/posts/{id}")
def delete_post(id: int, user: str = Depends(get_current_user)):

    cursor.execute("SELECT * FROM posts WHERE id = %s", (id,))
    db_post = cursor.fetchone()

    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")

    if db_post["user_email"] != user:
        raise HTTPException(status_code=403, detail="Not authorized")

    cursor.execute("DELETE FROM posts WHERE id = %s", (id,))
    conn.commit()

    return {"message": "Post deleted"}