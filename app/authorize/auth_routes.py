from fastapi import APIRouter, Request, HTTPException
from app.authorize.utils import hash_password, verify_password
from pydantic import BaseModel
from app.authorize.utils import create_access_token

router = APIRouter()


class UserCreate(BaseModel):
    email: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


@router.post("/register")
def register(user: UserCreate, request: Request):
    db = request.app.state.db

    email = user.email.lower()

    # check if exists
    db.execute("SELECT * FROM users WHERE email = %s", (email,))
    existing_user = db.fetchone()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")

    try:
        # 🔐 hash password
        hashed_password = hash_password(user.password)

        # 💾 insert into DB
        db.execute(
    "INSERT INTO users (email, password, role) VALUES (%s, %s, %s)",
    (email, hashed_password, "user")
)

        db.connection.commit()

        return {"message": "User created successfully"}

    except Exception as e:
        print("ERROR:", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login")
def login(user: UserLogin, request: Request):
    db = request.app.state.db

    email = user.email.lower()

    db.execute("SELECT * FROM users WHERE email = %s", (email,))
    db_user = db.fetchone()

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    stored_password = db_user["password"]

    if not verify_password(user.password, stored_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # ✅ CREATE TOKEN HERE
    token = create_access_token({"sub": email})

    return {
    "access_token": token,
    "token_type": "bearer",
    "role": db_user["role"],
    "email": db_user["email"]
}


@router.get("/users")
def get_users(request: Request):
    db = request.app.state.db

    db.execute("""
        SELECT id, email, role, created_at
        FROM users
        ORDER BY id ASC
    """)

    users = db.fetchall()

    return users