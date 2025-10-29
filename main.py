from math import radians, sin, cos, asin, sqrt
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from sqlmodel import SQLModel, Field as ORMField, Session, create_engine, select

# --- DB model ---
class Address(SQLModel, table=True):
    id: Optional[int] = ORMField(default=None, primary_key=True)
    name: str  # short label: "Home", "Office", etc.
    line1: Optional[str] = None
    city: Optional[str] = None
    latitude: float = ORMField(index=True)  
    longitude: float = ORMField(index=True) 


# Request 
class AddressCreate(BaseModel):
    name: str
    line1: Optional[str] = None
    city: Optional[str] = None
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

class AddressUpdate(BaseModel):
    name: Optional[str] = None
    line1: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)

# --- Application & DB setup ---
app = FastAPI(
    title="Address_Book",
    description="Minimal FastAPI service...",
    version="1.0.0",
)
engine = create_engine("sqlite:///./address.db", echo=False)
SQLModel.metadata.create_all(engine)

def haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0  # Earth radius in km
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2)) # Converting the coordinates from degrees to radians
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2 #Haversine formula
    return 2 * R * asin(sqrt(a))

# --- CRUD ---
@app.post("/addresses", response_model=Address, status_code=201)
def create_address(data: AddressCreate):
    with Session(engine) as db:
        obj = Address(**data.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

@app.get("/addresses/{addr_id}", response_model=Address)
def get_address(addr_id: int):
    with Session(engine) as db:
        obj = db.get(Address, addr_id)
        if not obj:
            raise HTTPException(404, "Address not found")
        return obj

@app.get("/addresses", response_model=List[Address])
def list_addresses():
    with Session(engine) as db:
        return db.exec(stmt).all()

@app.put("/addresses/{addr_id}", response_model=Address)
def update_address(addr_id: int, data: AddressUpdate):
    with Session(engine) as db:
        obj = db.get(Address, addr_id)
        if not obj:
            raise HTTPException(404, "Address not found")
        for k, v in data.model_dump(exclude_unset=True).items():
            setattr(obj, k, v)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

@app.delete("/addresses/{addr_id}", status_code=204)
def delete_address(addr_id: int):
    with Session(engine) as db:
        obj = db.get(Address, addr_id)
        if not obj:
            raise HTTPException(404, "Address not found")
        db.delete(obj)
        db.commit()
        return

# --- nearby search ---
@app.get("/addresses/near", response_model=List[Address])
def addresses_near(lat: float, lon: float, radius_km: float = 5.0, limit: int = 50):
    # find addresses within radius_km of (lat, lon)
    with Session(engine) as db:
        rows = db.exec(select(Address)).all()
        results = [a for a in rows if haversine_km(lat, lon, a.latitude, a.longitude) <= radius_km]
        return results[:limit]
