import httpx
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from app.dependancies import get_client

router = APIRouter()


async def get_gender(name: str, client: httpx.AsyncClient):
    """Get's gender info from genderize.io"""
    try:
        response = await client.get(
            url="https://api.genderize.io",
            params={"name": name}
        )
        response.raise_for_status()
        api_data = response.json()
        result = process_genderize_response(api_data)
        if result["edge_case"]:
            return JSONResponse(
                status_code=404,
                content={"status": "error", "message": "No prediction available for the provided name."}
            )
        return JSONResponse(
            status_code=200,
            content={"status": "success", "data": result["data"]}
        )
    except httpx.TimeoutException:
        return JSONResponse(
            status_code=502,
            content={"status": "error", "message": "Upstream or server failure"}
        )
    except httpx.HTTPStatusError:
        return JSONResponse(
            status_code=502,
            content={"status": "error", "message": "Upstream or server failure"}
        )
    except Exception:
        return {"status": "error", "message": "Upstream or server failure"}


def is_confident(response: dict):
    """
    Compute is_confident: true when probability >= 0.7 AND sample_size >= 100.
    Both conditions must pass. If either fails, it's false
    """
    probability = response.get("probability", None)
    sample_size = response.get("count", None)
    if sample_size is None or probability is None:
        return False
    return probability >= 0.7 and sample_size >= 100


def process_genderize_response(response: dict):
    """Processes the response from genderize.io to return a more user-friendly output"""
    if response.get("gender", None) is None or response.get("count", 0) <= 0:
        return {"edge_case": True}
    data = {}
    data["name"] = response.get("name", None)
    data["gender"] = response.get("gender", None)
    data["probability"] = response.get("probability", 0.00)
    data["sample_size"] = response.get("count", 0)
    data["processed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["is_confident"] = is_confident(response)

    return {"edge_case": False, "data": data}

@router.get("/classify")
async def classify_name(name: str = Query(None), client: httpx.AsyncClient = Depends(get_client)):

    # Handling 400 - missing or empty name
    if name is None or name.strip() == "":
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": "Missing or empty parameter."}
        )

    # Handling 422 - name is not a valid string (contains digits or special chars)
    if not name.replace(" ", "").replace("-", "").isalpha():
        return JSONResponse(
            status_code=422,
            content={"status": "error", "message": "Unprocessable Entity: name is not a string"}
        )
    response = await get_gender(name, client)
    return response


