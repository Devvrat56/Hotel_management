from fastapi import FastAPI, HTTPException
import json
import os

app = FastAPI(title="Hotel Management API (Local Storage)")

DATA_FILE = "hotels.json"

# Load data from JSON file
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

# Save data to JSON file
def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Create hotel
@app.post("/hotels/")
def create_hotel(hotel: dict):
    hotels = load_data()
    hotel["id"] = len(hotels) + 1
    hotels.append(hotel)
    save_data(hotels)
    return hotel

# Get all hotels
@app.get("/hotels/")
def get_hotels():
    return load_data()

# Get single hotel
@app.get("/hotels/{hotel_id}")
def get_hotel(hotel_id: int):
    hotels = load_data()
    for hotel in hotels:
        if hotel["id"] == hotel_id:
            return hotel
    raise HTTPException(status_code=404, detail="Hotel not found")

# Update hotel
@app.put("/hotels/{hotel_id}")
def update_hotel(hotel_id: int, updated_hotel: dict):
    hotels = load_data()
    for hotel in hotels:
        if hotel["id"] == hotel_id:
            hotel.update(updated_hotel)
            save_data(hotels)
            return hotel
    raise HTTPException(status_code=404, detail="Hotel not found")

# Delete hotel
@app.delete("/hotels/{hotel_id}")
def delete_hotel(hotel_id: int):
    hotels = load_data()
    for hotel in hotels:
        if hotel["id"] == hotel_id:
            hotels.remove(hotel)
            save_data(hotels)
            return {"message": "Hotel deleted successfully"}
    raise HTTPException(status_code=404, detail="Hotel not found")
