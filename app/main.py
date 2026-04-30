from fastapi import FastAPI, Response, status, HTTPException, Depends
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional
from random import randrange
import psycopg2
from psycopg2.extras import RealDictCursor
import time
from fastapi import Body
from app.authorize.utils import hash_password, verify_password, create_access_token
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI() # try accept is used to prevent the server crash and to check  a small piece of code is working properly rather than crashing a whole server and checking and breaking down of whole code
#front end and aback end are two different applications we use api for different applications noy for same we only call if we wnt  to execute a thing in our app

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Post(BaseModel):
    
    title:str
    content:str
    published: bool = True
    rating: Optional[int]=None

while True:

    try:
       conn = psycopg2.connect(host = 'localhost',database = 'fastapi',user = 'postgres',password = 'honey0343', cursor_factory= RealDictCursor)
       cursor = conn.cursor()
       app.state.db = cursor
       print("database connection was successfully established")
       break
    except Exception as erorr:
       print ("connection to database has failed")
       print("error:", erorr)
       time.sleep(2)


my_posts =[{"title": "title of post 1", "content": "content of post 1","id":1},{"title": "favourite foods", "content": "i like pizza", "id": 2}]


def find_post(id):
   for p in my_posts:
      if p["id"] == id:
         return p
      

def find_index_post(id):
    for i,p in enumerate(my_posts):
        if p['id'] == id: 
          return i


@app.get("/")
def read_root():
    return {"Hello": "World"}

from app.routes import posts

app.include_router(posts.router)


from app.routes import create_posts

app.include_router(create_posts.router)


#/posts/1

from app.routes import delete_post

app.include_router(delete_post.router)

from app.routes import update_post


app.include_router(update_post.router)


from app.routes import posts

app.include_router(posts.router)


from app.authorize import auth_routes

app.include_router(auth_routes.router, prefix="/auth")