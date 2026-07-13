"""
Property listings.

Mock in-memory data for demo purposes. In a real deployment this would
come from a database (Postgres, etc). Kept deliberately simple so the
project is easy to reason about and extend.
"""
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/properties", tags=["properties"])

PROPERTIES = [
    {
        "id": "prop_001",
        "title": "3-Bedroom Duplex, Lekki Phase 1",
        "location": "Lekki Phase 1, Lagos",
        "price_ngn": 85_000_000,
        "type": "sale",
        "bedrooms": 3,
        "bathrooms": 4,
        "size_sqm": 280,
        "description": "Modern duplex with BQ, fitted kitchen, and 24/7 estate security.",
        "image": "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2",
        "agent": {"name": "Adaeze Realty", "verified": True},
    },
    {
        "id": "prop_002",
        "title": "2-Bedroom Flat, Yaba",
        "location": "Yaba, Lagos",
        "price_ngn": 1_800_000,
        "type": "rent",
        "bedrooms": 2,
        "bathrooms": 2,
        "size_sqm": 90,
        "description": "Newly renovated flat close to tech hubs and UNILAG.",
        "image": "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267",
        "agent": {"name": "Chidi Properties", "verified": True},
    },
    {
        "id": "prop_003",
        "title": "5-Bedroom Detached House, Ikoyi",
        "location": "Ikoyi, Lagos",
        "price_ngn": 320_000_000,
        "type": "sale",
        "bedrooms": 5,
        "bathrooms": 6,
        "size_sqm": 550,
        "description": "Waterfront property with private jetty access and staff quarters.",
        "image": "https://images.unsplash.com/photo-1613977257363-707ba9348227",
        "agent": {"name": "Prestige Homes NG", "verified": True},
    },
    {
        "id": "prop_004",
        "title": "Studio Apartment, Palm Grove",
        "location": "Palm Grove, Lagos",
        "price_ngn": 900_000,
        "type": "rent",
        "bedrooms": 1,
        "bathrooms": 1,
        "size_sqm": 45,
        "description": "Compact studio ideal for young professionals, close to Ilupeju.",
        "image": "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688",
        "agent": {"name": "Palm Grove Estates", "verified": True},
    },
]


@router.get("")
def list_properties(type: str | None = None):
    if type:
        return [p for p in PROPERTIES if p["type"] == type]
    return PROPERTIES


@router.get("/{property_id}")
def get_property(property_id: str):
    for p in PROPERTIES:
        if p["id"] == property_id:
            return p
    raise HTTPException(status_code=404, detail="Property not found")
