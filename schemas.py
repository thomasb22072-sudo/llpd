"""
Database Schemas

Define your MongoDB collection schemas here using Pydantic models.
Each Pydantic model represents a collection in your database.
Model name is converted to lowercase for the collection name:
- User -> "user"
- Product -> "product"
- Review -> "review"
"""

from pydantic import BaseModel, Field
from typing import Optional

class Review(BaseModel):
    """
    Customer reviews submitted from the website
    Collection name: "review"
    """
    name: str = Field(..., min_length=1, max_length=100, description="Reviewer name")
    rating: int = Field(..., ge=1, le=5, description="Star rating 1-5")
    message: str = Field(..., min_length=3, max_length=2000, description="Review message")
    location: Optional[str] = Field(None, max_length=120, description="Optional city/town")

# Example schemas (kept for reference; not used by app)
class User(BaseModel):
    name: str
    email: str
    address: str
    age: Optional[int] = None
    is_active: bool = True

class Product(BaseModel):
    title: str
    description: Optional[str] = None
    price: float
    category: str
    in_stock: bool = True
