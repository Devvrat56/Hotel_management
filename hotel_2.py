from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import json
import os
from typing import List, Optional

app = FastAPI(
    title="Hotel Management API (Local Storage)",
    description="A simple hotel management API with local JSON storage",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = "hotels.json"

# Initialize data file if it doesn't exist
def init_data_file():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump([], f, indent=4)

# Load data from JSON file
def load_data():
    init_data_file()
    with open(DATA_FILE, "r") as f:
        return json.load(f)

# Save data to JSON file
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Hotel model validation
def validate_hotel(hotel: dict):
    required_fields = ["name", "location", "rating", "price_range"]
    for field in required_fields:
        if field not in hotel:
            raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
    
    if not isinstance(hotel.get("rating"), (int, float)) or not (0 <= hotel.get("rating", 0) <= 5):
        raise HTTPException(status_code=400, detail="Rating must be a number between 0 and 5")

# Create hotel
@app.post("/hotels/", response_model=dict)
def create_hotel(hotel: dict):
    validate_hotel(hotel)
    hotels = load_data()
    
    # Generate unique ID
    if hotels:
        hotel_id = max(h["id"] for h in hotels) + 1
    else:
        hotel_id = 1
    
    hotel["id"] = hotel_id
    hotels.append(hotel)
    save_data(hotels)
    return hotel

# Get all hotels
@app.get("/hotels/", response_model=List[dict])
def get_hotels():
    return load_data()

# Get single hotel
@app.get("/hotels/{hotel_id}", response_model=dict)
def get_hotel(hotel_id: int):
    hotels = load_data()
    for hotel in hotels:
        if hotel["id"] == hotel_id:
            return hotel
    raise HTTPException(status_code=404, detail="Hotel not found")

# Update hotel
@app.put("/hotels/{hotel_id}", response_model=dict)
def update_hotel(hotel_id: int, updated_hotel: dict):
    validate_hotel(updated_hotel)
    hotels = load_data()
    for hotel in hotels:
        if hotel["id"] == hotel_id:
            # Preserve the ID
            updated_hotel["id"] = hotel_id
            hotel.update(updated_hotel)
            save_data(hotels)
            return hotel
    raise HTTPException(status_code=404, detail="Hotel not found")

# Delete hotel
@app.delete("/hotels/{hotel_id}")
def delete_hotel(hotel_id: int):
    hotels = load_data()
    for i, hotel in enumerate(hotels):
        if hotel["id"] == hotel_id:
            deleted_hotel = hotels.pop(i)
            save_data(hotels)
            return {"message": "Hotel deleted successfully", "deleted_hotel": deleted_hotel}
    raise HTTPException(status_code=404, detail="Hotel not found")

# Health check endpoint
@app.get("/")
def read_root():
    return {"message": "Hotel Management API is running", "version": "1.0.0"}

# Run the application
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)