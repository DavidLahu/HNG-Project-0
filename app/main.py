from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
import httpx


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code = exc.status_code,
        content = {
            "status": "error",
            "message": exc.detail
        }
    )

@app.get("/")
async def root():
    return {"status": "Up and running"}
    

@app.get("/api/classify")
async def classify_name(name: str = Query()):
    if not isinstance(name, str):
        raise HTTPException(status_code=422, detail="Name must be a string")

    cleaned_name = name.strip()
    if not cleaned_name:
        raise HTTPException(status_code=400, detail="Missing or empty name parameter")

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(
                "https://api.genderize.io",
                params={"name": cleaned_name},
                )
    except httpx.TimeoutException:
        raise HTTPException(status_code=502, detail="Upstream service timeout")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Failed to reach service")

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Upstream service returned an invalid response")

    payload = response.json()
    
    returned_name = payload.get("name")
    gender = payload.get("gender")
    probability = payload.get("probability")
    sample_size = payload.get("count")
    
    is_confident = (probability is not None 
                    and probability >= 0.7
                    and sample_size is not None
                    and sample_size >= 100)

    processed_time = (datetime.now(timezone.utc)
                    .replace(microsecond=0)
                    .isoformat()
                    .replace("+00:00", "Z")
                    )

    if not gender or sample_size == 0:
        raise HTTPException(status_code=422, detail="No prediction available for the provided name")

    return_payload = {
    "status": "success",
    "data": {
    "name": returned_name,
    "gender": gender,
    "probability": probability,
    "sample_size": sample_size,
    "is_confident": is_confident,
    "processed_at": processed_time
    }
        }

    return return_payload