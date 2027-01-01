from fastapi import FastAPI, Form, HTTPException, Depends, Request
from fastapi.security.api_key import APIKeyHeader
from typing import List, Dict, Any
from pydantic import BaseModel
import memlog
import model_store
from scoring import score
from fastapi.responses import HTMLResponse, JSONResponse
import re
import os

app = FastAPI()


API_TOKEN = os.getenv("API_TOKEN")
api_key_header = APIKeyHeader(name="Authorization", auto_error=False)

if API_TOKEN:
  print("API_TOKEN specified, authorization enabled") 
else:
  print("API_TOKEN not specified, authorization DISABLED. Do not expose the service to public")


BATCH_SIZE = int(os.getenv("BATCH_SIZE", "16"))

memlog.log("libraries imported")

# Load the quantized model from MODEL_DIR (built once, see model_store.py)
model = model_store.load()
memlog.log("model loaded")

class TextInput(BaseModel):
    tags: List[str]

def get_api_key(api_key_header: str = Depends(api_key_header)):
    if API_TOKEN and api_key_header != API_TOKEN:

        raise HTTPException(status_code=403, detail=f"Could not validate credentials")
    return api_key_header

@app.post("/detoxify/")
async def detoxify(request: Request, tags: str = Form(None), api_key: str = Depends(get_api_key)):
    if request.headers.get("Content-Type") == "application/json":
        json_body = await request.json()
        input_text = json_body['tags']
    else:
        input_text = re.split(r'\r\n|[\r\n]', tags) if tags else []

    memlog.reset_peak()
    # Only sizes are logged, never the texts themselves.
    sizes = f"tags={len(input_text)} chars={sum(map(len, input_text))} batch_size={BATCH_SIZE}"
    memlog.log(f"request start, {sizes}")
    labeled_predictions = score(model, input_text, BATCH_SIZE)
    memlog.log(f"request end, {sizes}")

    response_data = {
        "predictions": labeled_predictions
    }
    
    return JSONResponse(response_data)

@app.get("/", response_class=HTMLResponse)
async def form_post():
    return """
        <h2>Detoxify Model Test Form</h2>
        <form action="/detoxify/" method="post">
            <textarea name="tags" rows="10" cols="30"></textarea><br>
            <input type="submit">
        </form>
    """
