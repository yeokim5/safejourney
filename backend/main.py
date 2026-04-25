import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

from backend.analyzer import analyze_ingredients
from backend.genotoxicity import analyze_genotoxicity

app = FastAPI(title="SafeScan API", description="Carcinogenicity analysis for consumer products")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalysisRequest(BaseModel):
    ingredients: str
    product_name: str = ""


@app.post("/analyze")
async def analyze(request: AnalysisRequest):
    if not request.ingredients.strip():
        raise HTTPException(status_code=400, detail="Ingredients list cannot be empty")
    try:
        result = analyze_ingredients(request.ingredients)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/genotoxicity")
async def genotoxicity(file: UploadFile = File(...)):
    allowed = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    media_type = file.content_type or "image/jpeg"
    if media_type not in allowed:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {media_type}. Use JPEG, PNG, or WEBP.")
    try:
        image_bytes = await file.read()
        result = analyze_genotoxicity(image_bytes, media_type=media_type)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    return {"status": "ok"}
