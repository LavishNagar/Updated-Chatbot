

import os
import re
import joblib
from typing import Any, Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# ✅ Load environment variables
load_dotenv()

# ✅ Model path
MODEL_PATH = r"C:\Users\lavis\OneDrive\Documents\Desktop\Chatbot\Real estate chatbot\backend-python\complex_price_model_v2.pkl"

# ✅ Load model using joblib
model = None
try:
    model = joblib.load(MODEL_PATH)
    print(f"✅ Model loaded successfully from {MODEL_PATH}")
except Exception as e:
    print(f"❌ Failed to load model: {e}")

# ✅ FastAPI setup
app = FastAPI(title="Real Estate ML + NLP API")

# ✅ Enable CORS for frontend (React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # adjust if needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Example Pydantic model for incoming property data
class PropertyPayload(BaseModel):
    property_type: str  # "SFH" or "Condo"
    lot_area: float
    building_area: float
    bedrooms: int
    bathrooms: int
    year_built: int
    has_pool: bool
    has_garage: bool
    school_rating: int

# ✅ NLP request model
class NLPRequest(BaseModel):
    text: str

# ✅ Simple NLP parser for text input
def simple_nlp_parse(text: str) -> Dict[str, Any]:
    text = text.lower()
    parsed = {}

    # Budget
    m = (
        re.search(r'under\s*\$?([\d,]+)', text) or
        re.search(r'\$([\d,]+)', text) or
        re.search(r'below\s*\$?([\d,]+)', text)
    )
    if m:
        parsed['budget'] = int(m.group(1).replace(',', ''))

    # Bedrooms
    m = re.search(r'(\d+)\s*(bhk|bedroom|bedrooms)', text)
    if m:
        parsed['bedrooms'] = int(m.group(1))

    # Location
    m = re.search(r'\b(?:in|at)\s+([A-Za-z ]{2,30})', text)
    if m:
        parsed['location'] = m.group(1).strip().title()

    return parsed

# ✅ Prediction endpoint
@app.post("/predict")
async def predict(payload: PropertyPayload):
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded.")

    try:
        # Convert payload to DataFrame (1 row)
        import pandas as pd
        df = pd.DataFrame([payload.dict()])

        # Predict price
        pred = model.predict(df)
        return {"predicted_price": float(pred[0]), "input": payload.dict()}

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {e}")

# ✅ NLP endpoint
@app.post("/nlp")
async def nlp_parse(req: NLPRequest):
    text = req.text
    return simple_nlp_parse(text)

# ✅ Root endpoint
@app.get("/")
async def root():
    return {"status": "ok"}
