import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from db import get_db, init_db
from routers.stats import router as stats_router

app = FastAPI()
init_db()

app.include_router(stats_router)


@app.get("/api/usecases")
def list_usecases():
    conn = get_db()
    rows = conn.execute("SELECT * FROM usecases ORDER BY rowid DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/api/usecases/{usecase_id}")
def get_usecase(usecase_id: str):
    conn = get_db()
    row = conn.execute("SELECT * FROM usecases WHERE id = ?", (usecase_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Use case not found")
    return dict(row)


@app.post("/api/usecases")
async def create_usecase(request: Request):
    data = await request.json()
    new_id = str(uuid.uuid4())
    conn = get_db()
    conn.execute(
        "INSERT INTO usecases (id, title, body, ai_tool, time_saved_minutes) VALUES (?, ?, ?, ?, ?)",
        (
            new_id,
            data["title"],
            data["body"],
            data["ai_tool"],
            int(data["time_saved_minutes"]),
        ),
    )
    conn.commit()
    conn.close()
    return {"id": new_id}


@app.delete("/api/usecases")
def delete_all_usecases():
    conn = get_db()
    cursor = conn.execute("DELETE FROM usecases")
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    return {"deleted": deleted}


@app.get("/stats")
def serve_stats():
    return FileResponse("static/index.html")


@app.get("/usecase/{rest:path}")
def serve_spa(rest: str):
    return FileResponse("static/index.html")


app.mount("/", StaticFiles(directory="static", html=True), name="static")
