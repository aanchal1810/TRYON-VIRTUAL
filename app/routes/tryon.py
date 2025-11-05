from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routes.tryon import router as tryon_router
import uvicorn

app = FastAPI(title="Virtual Try-On API")

# Include routes
app.include_router(tryon_router, prefix="/api", tags=["try-on"])

# Serve output images
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

@app.get("/")
def home():
    return {
        "message": "Virtual Try-On API",
        "endpoints": {
            "train": "POST /api/train?epochs=50",
            "tryon": "POST /api/tryon (upload user & outfit images)",
            "model_info": "GET /api/model_info"
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)