import os
import httpx
from fastapi import FastAPI, HTTPException, Query
from dotenv import load_dotenv

load_dotenv()

TABLO_API_KEY = os.getenv("TABLO_API_KEY")
BASE_URL = "https://api.tabloapi.ru"

app = FastAPI()

@app.get("/flight-status")
async def get_flight_status(
    flight_iata: str = Query(..., description="Номер рейса, например SU100"),
    airport: str = Query(..., description="Код аэропорта, например SVO"),
    date: str = Query(..., description="Дата в формате YYYY-MM-DD")
):
    """Принимает номер рейса, аэропорт и дату, возвращает статус из Tablo API."""
    if not TABLO_API_KEY:
        raise HTTPException(status_code=500, detail="Tablo API key is not configured")

    url = f"{BASE_URL}/v1/flights/{flight_iata}"
    headers = {"X-API-Key": TABLO_API_KEY}
    params = {"airport": airport, "date": date}

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers, params=params)

    if response.status_code != 200:
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Flight {flight_iata} not found")
        raise HTTPException(status_code=response.status_code, detail=response.text)

    data = response.json()
    if not data.get("data"):
        raise HTTPException(status_code=404, detail=f"Flight {flight_iata} not found")

    return data["data"]
    