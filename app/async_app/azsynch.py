from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import asyncpg
from fastapi import FastAPI, HTTPException, Depends
from app.authorize.dependencies import get_current_user


app = FastAPI(dependencies=[Depends(get_current_user)])


class AsyncModel(BaseModel):
    name: str
    parameters: bool
    params: Optional[str] = None



@app.on_event("startup")
async def startup():
    app.state.db = await asyncpg.connect(
        user="postgres",
        password="honey0343",
        database="fastapi",
        host="localhost"
    )
    print("Async DB connected")


@app.on_event("shutdown")
async def shutdown():
    await app.state.db.close()
    print(" DB connection closed")



@app.get("/async")
async def get_data():
    try:
        rows = await app.state.db.fetch("SELECT * FROM async;")
        return {"data": [dict(row) for row in rows]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



@app.post("/async")
async def create_data(item: AsyncModel):
    try:
        query = """
        INSERT INTO async (name, parameters, params)
        VALUES ($1, $2, $3)
        RETURNING *;
        """

        row = await app.state.db.fetchrow(
            query,
            item.name,
            item.parameters,
            item.params
        )

        return {
            "message": "Inserted successfully ",
            "data": dict(row)
        }

    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))



@app.put("/async/{id}")
async def update_data(id: int, item: AsyncModel):
    try:
        query = """
        UPDATE async
        SET name = $1, parameters = $2, params = $3
        WHERE id = $4
        RETURNING *;
        """

        row = await app.state.db.fetchrow(
            query,
            item.name,
            item.parameters,
            item.params,
            id
        )

        if row is None:
            raise HTTPException(status_code=404, detail="Not found")

        return {
            "message": "Updated successfully",
            "data": dict(row)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/async/{id}")
async def delete_data(id: int):
    try:
        query = "DELETE FROM async WHERE id = $1 RETURNING *;"

        row = await app.state.db.fetchrow(query, id)

        if row is None:
            raise HTTPException(status_code=404, detail="Not found")

        return {
            "message": "Deleted successfully",
            "data": dict(row)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))