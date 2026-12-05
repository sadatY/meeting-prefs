from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

mongo_url = os.getenv("MONGO_URL", "mongodb://mongo:27017/")
client = MongoClient(mongo_url)
db = client["assistant_db"]
collection = db["preferences"]

class Preference(BaseModel):
    preferred_time: str

@app.get("/preference")
def get_preference():
    doc = collection.find_one({"user_id": "default_user"}, {"_id": 0})
    if doc:
        return {"preferred_time": doc["preferred_time"]}
    return {"preferred_time": "morning"}

@app.post("/preference")
def save_preference(pref: Preference):
    collection.update_one(
        {"user_id": "default_user"},
        {"$set": {"preferred_time": pref.preferred_time}},
        upsert=True
    )
    return {"status": "saved", "preferred_time": pref.preferred_time}
