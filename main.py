import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from database import db, create_document, get_documents
from schemas import Review

app = FastAPI(title="CJ's Landscaping API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "CJ's Landscaping backend is running"}

@app.get("/test")
def test_database():
    """Quick connectivity check"""
    try:
        collections = db.list_collection_names() if db else []
        return {"backend": "ok", "db": bool(db), "collections": collections}
    except Exception as e:
        return {"backend": "ok", "db": False, "error": str(e)}

# ----- Reviews Endpoints -----
class ReviewCreate(BaseModel):
    name: str
    rating: int
    message: str
    location: Optional[str] = None

@app.post("/reviews")
def create_review(payload: ReviewCreate):
    """Create a review. If database isn't configured, respond gracefully."""
    try:
        if not db:
            # Respond with success to avoid frontend errors, but mark as unavailable
            return {"status": "unavailable", "message": "Database not configured; review not saved."}
        review = Review(**payload.model_dump())
        inserted_id = create_document("review", review)
        return {"id": inserted_id, "status": "created"}
    except Exception as e:
        # Return a controlled error instead of 500 to keep frontend functional
        return {"status": "error", "message": str(e)}

@app.get("/reviews")
def list_reviews(limit: int = 50):
    """List reviews; if database isn't configured, return an empty list."""
    try:
        if not db:
            return {"items": []}
        docs = get_documents("review", {}, limit)
        # Normalize ObjectId to string and sort newest first by created_at
        for d in docs:
            if "_id" in d:
                d["id"] = str(d.pop("_id"))
        docs.sort(key=lambda x: x.get("created_at", 0), reverse=True)
        return {"items": docs}
    except Exception as e:
        # Return a controlled error to avoid 500s in the browser
        return {"items": [], "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
