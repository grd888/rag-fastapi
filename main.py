import os
import shutil
import logging
from fastapi import FastAPI, UploadFile, HTTPException
from openai import OpenAI
from pydantic import BaseModel

from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

class Question(BaseModel):
    question: str


UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED_EXTENSIONS = {".txt", ".pdf"}


@app.post("/uploadfile/")
async def create_upload_file(file: UploadFile):
    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Only .txt and .pdf are allowed.",
        )

    file_location = os.path.join(UPLOAD_DIR, file.filename)

    try:
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception:
        logger.exception("Failed to save uploaded file %s", file.filename)
        raise HTTPException(
            status_code=500, detail="An error occurred while saving the file."
        )
    finally:
        await file.close()

    return {"info": "File saved", "filename": file.filename}


@app.post("/ask/")
async def ask_question(question: Question):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.chat.completions.create(
        model="gpt-4o-mini", messages=[{"role": "user", "content": question.question}]
    )
    return {"answer": response.choices[0].message.content}
