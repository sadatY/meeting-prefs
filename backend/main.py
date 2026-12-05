from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
from typing import Optional
import os

app = FastAPI()

mongo_url = os.getenv("MONGO_URL", "mongodb://mongo:27017/")
client = MongoClient(mongo_url)
db = client["assistant_db"]
collection = db["preferences_list"]

class PreferenceRule(BaseModel):
    days: list[str]
    start_time: str
    end_time: str
    status: Optional[str] = "ok"
    specific_date: Optional[str] = None

@app.get("/preferences")
def get_preferences():
    items = []
    for doc in collection.find({"user_id": "default_user"}):
        items.append({
            "id": str(doc["_id"]),
            "days": doc["days"],
            "start_time": doc["start_time"],
            "end_time": doc["end_time"],
            "status": doc.get("status", "ok"),
            "specific_date": doc.get("specific_date")
        })
    return items

@app.post("/preferences")
def add_preference(rule: PreferenceRule):
    if rule.start_time >= rule.end_time:
        raise HTTPException(status_code=400, detail="Invalid time range")
    res = collection.insert_one({
        "user_id": "default_user",
        "days": rule.days,
        "start_time": rule.start_time,
        "end_time": rule.end_time,
        "status": rule.status or "ok",
        "specific_date": rule.specific_date
    })
    return {"status": "saved", "id": str(res.inserted_id)}

@app.delete("/preferences/{rule_id}")
def delete_preference(rule_id: str):
    collection.delete_one({"_id": ObjectId(rule_id), "user_id": "default_user"})
    return {"status": "deleted"}

if os.path.exists("static/assets"):
    app.mount("/assets", StaticFiles(directory="static/assets"), name="assets")

@app.get("/{full_path:path}")
def serve_react(full_path: str):
    return FileResponse("static/index.html")
