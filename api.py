from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import shutil
import os
import uuid
from video_trimmer import process_video

app = FastAPI()

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
MAX_FILE_SIZE = 100 * 1024 * 1024 # 100 MB
ALLOWED_EXTENSIONS = {".mp4", ".avi", ".mkv"}

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

@app.get("/")
def read_root():
    return {"message": "Animal Video Trimmer API is running!"}

@app.post("/trim")
async def trim_video(
    file: UploadFile = File(...),
    objects: str = Form(..., description="Comma-separated list of objects to remove (e.g., 'dog,cat')"),
    request: Request = None
):
    try:
        # Generate unique filenames
        file_id = str(uuid.uuid4())
        input_filename = f"{file_id}_{file.filename}"
        output_filename = f"{file_id}_output.avi"
        
        input_path = os.path.join(UPLOAD_DIR, input_filename)
        output_path = os.path.join(OUTPUT_DIR, output_filename)

        # Check file extension
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="Invalid file type. Only MP4, AVI, and MKV are allowed.")

        # Save uploaded file
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Check file size
        file_size = os.path.getsize(input_path)
        if file_size > MAX_FILE_SIZE:
            os.remove(input_path)
            raise HTTPException(status_code=400, detail="File size exceeds the 100MB limit.")

        # Parse objects
        animals_to_remove = [x.strip() for x in objects.split(",") if x.strip()]
        if not animals_to_remove:
            raise HTTPException(status_code=400, detail="At least one object must be specified.")

        # Process video
        # We use a default buffer of 1.0s as per previous tuning
        result = process_video(input_path, output_path, animals_to_remove, buffer_seconds=1.0)

        # Return the download link
        download_url = f"{request.base_url}outputs/{output_filename}"
        
        return JSONResponse(content={
            "status": "success",
            "message": "Video processed successfully",
            "download_url": download_url,
            "filename": f"trimmed_{file.filename}.avi",
            "details": result
        })

    except Exception as e:
        # Cleanup on error (optional, but good practice)
        if os.path.exists(input_path):
            os.remove(input_path)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
