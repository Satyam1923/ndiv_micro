from fastapi import FastAPI, UploadFile, File
from supabase import create_client, Client
from dotenv import load_dotenv
import numpy as np
import cv2
import fastiecm
import os
from storage3.exceptions import StorageApiError
import uuid



load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI()

def contrast_stretch(image):
    in_min = np.percentile(image, 5)
    in_max = np.percentile(image, 95)

    out_min = 0.0
    out_max = 255.0

    out = image - in_min
    out *= ((out_min - out_max) / (in_min - in_max))
    out += in_min

    return out


def calc_ndvi(image):
    b, g, r = cv2.split(image)
    bottom = (r.astype(float) + b.astype(float))
    bottom[bottom == 0] = 0.01
    ndvi = (b.astype(float) - r) / bottom
    return ndvi

@app.get("/")
def health():
    return "Hello from api"

@app.post("/ndvi")
async def ndvi_endpoint(file: UploadFile = File(...)):

    image_bytes = await file.read()
    npimg = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(npimg, cv2.IMREAD_COLOR)

    contrasted = contrast_stretch(image)
    ndvi_val = calc_ndvi(contrasted)
    ndvi_contrast = contrast_stretch(ndvi_val)
    ndvi_uint8 = ndvi_contrast.astype(np.uint8)
    color_mapped = cv2.applyColorMap(ndvi_uint8, fastiecm.fastiecm)

    _, buffer = cv2.imencode(".png", color_mapped)
    image_data = buffer.tobytes()

    bucket_name = "ndvi_images"
    ndvi_filename = f"ndvi_{uuid.uuid4()}.png"

    try:
        supabase.storage.from_(bucket_name).upload(
            ndvi_filename,
            image_data,
            file_options={"content-type": "image/png"}
        )
    except StorageApiError as e:
        return {"error": "Upload failed", "details": str(e)}

    public_url = supabase.storage.from_(bucket_name).get_public_url(ndvi_filename)

    return {
        "message": "NDVI image processed and uploaded successfully",
        "file_url": public_url
    }