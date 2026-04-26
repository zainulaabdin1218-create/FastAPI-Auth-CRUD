from fastapi import APIRouter,Request, Depends,  HTTPException
from app.main import cursor
from app.authorize.dependencies import get_current_user

router = APIRouter(prefix="/posts")

@router.get("/")
def get_posts(request: Request, user=Depends(get_current_user)):
    db = request.app.state.db
    cursor = db

    try:
        cursor.execute(
    "SELECT * FROM posts WHERE user_email = %s;",
    (user,)
)

        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        posts = [dict(zip(columns, row)) for row in rows]

        return {
            "message": "Protected route working",
            "user": user,
            "data": posts
        }

    except Exception as e:
        return {"error": str(e)}