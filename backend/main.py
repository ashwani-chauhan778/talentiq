

import os
from fastapi import Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from services.matching_engine import MatchingEngine
from fastapi import FastAPI, UploadFile, File, HTTPException
from pathlib import Path
from services.skill_extractor import SkillExtractor
from services.resume_parser import ResumeParser
from services.jd_analyzer import JobDescriptionAnalyzer
from schemas.job_schema import JobDescriptionRequest
from services.skill_gap_analyzer import SkillGapAnalyzer
PUBLIC_DEMO = os.getenv("TALENTIQ_PUBLIC_DEMO") == "1"
app = FastAPI(
    docs_url=None if PUBLIC_DEMO else "/docs",
    redoc_url=None if PUBLIC_DEMO else "/redoc",
    openapi_url=None if PUBLIC_DEMO else "/openapi.json",
    title="TalentIQ AI",
    description="AI-Powered Recruitment Intelligence System",
    version="1.0.0"
)
matching_engine = MatchingEngine()
parser = ResumeParser()
skill_extractor = SkillExtractor()
jd_analyzer = JobDescriptionAnalyzer(skill_extractor)
skill_gap_analyzer = SkillGapAnalyzer()
MAX_FILE_SIZE = 5 * 1024 * 1024


@app.middleware("http")
async def restrict_public_demo(request: Request, call_next):
    if PUBLIC_DEMO and request.url.path.startswith("/api/") and (
        request.method != "GET"
        or request.url.path not in {"/api/v1/config", "/api/v1/demo"}
    ):
        return JSONResponse({"detail": "Disabled in the public demo."}, status_code=403)
    return await call_next(request)


@app.get("/api/v1/config")
def config():
    return {"public_demo": PUBLIC_DEMO}


@app.get("/api/v1/demo")
def demo():
    from io import BytesIO
    from docx import Document
    from starlette.datastructures import Headers

    buffer = BytesIO()
    document = Document()
    document.add_heading("Synthetic candidate", 0)
    document.add_paragraph(
        "Python, SQL, Docker. Built a FastAPI service and an NLP text classifier."
    )
    document.save(buffer)
    buffer.seek(0)
    return match_resume_to_job(
        UploadFile(file=buffer, filename="synthetic.docx", headers=Headers()),
        "Junior AI/ML Engineer",
        "Required Skills:\nPython, SQL, FastAPI, TensorFlow\nPreferred Skills:\nDocker, PyTorch",
    )


@app.get("/")
def home():
    if PUBLIC_DEMO:
        return RedirectResponse("/app/")
    return {
        "project": "TalentIQ AI",
        "message": "Backend is running successfully",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/api/v1/resume/upload")
def upload_resume(file: UploadFile = File(...)):

    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    try:
        if extension not in {".pdf", ".docx"}:
            raise HTTPException(
                status_code=415,
                detail="Only PDF and DOCX files are supported"
            )

        content = file.file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 5 MB"
            )

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        try:
            result = parser.parse(content, filename)
            skills = skill_extractor.extract_skills(
            result["extracted_text"]
            )

            result["skills"] = skills

        except Exception:
            raise HTTPException(
                status_code=422,
                detail="Unable to extract readable resume text"
            )

        return {
            "success": True,
            "message": "Resume parsed successfully",
            "data": result
        }

    finally:
        file.file.close()


@app.post("/api/v1/job/analyze")
def analyze_job(request: JobDescriptionRequest):

    result = jd_analyzer.analyze(
        request.job_title,
        request.job_description
    )

    return {
        "success": True,
        "message": "Job description analyzed successfully",
        "data": result
    }



@app.post("/api/v1/match")
def match_resume_to_job(
    file: UploadFile = File(...),
    job_title: str = Form(...),
    job_description: str = Form(...)
):

    filename = file.filename or ""

    extension = Path(filename).suffix.lower()

    try:

        if extension not in {".pdf", ".docx"}:
            raise HTTPException(
                status_code=415,
                detail="Only PDF and DOCX are supported"
            )

        content = file.file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds 5 MB"
            )

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Resume file is empty"
            )

        if not 2 <= len(job_title.strip()) <= 150:
            raise HTTPException(
                status_code=422,
                detail="Invalid job title length"
            )

        if not 20 <= len(job_description.strip()) <= 20000:
            raise HTTPException(
                status_code=422,
                detail="Invalid job description length"
            )

        try:

            resume_data = parser.parse(
                content,
                filename
            )

        except Exception:

            raise HTTPException(
                status_code=422,
                detail="Unable to parse resume"
            )

        resume_data["skills"] = (
            skill_extractor.extract_skills(
                resume_data["extracted_text"]
            )
        )

        job_data = jd_analyzer.analyze(
            job_title,
            job_description
        )

        result = matching_engine.match(
            resume_data,
            job_data,
            job_description
        )

        result["skill_gap_analysis"] = skill_gap_analyzer.analyze(resume_data, job_data)
        return {
            "success": True,
            "message": "Matching completed successfully",
            "data": result
        }

    finally:

        file.file.close()

from services.workspace import router
from fastapi.staticfiles import StaticFiles
app.include_router(router)
ui = Path(__file__).resolve().parent.parent / 'frontend' / 'dist'
if ui.is_dir():
    app.mount('/app', StaticFiles(directory=ui, html=True), name='frontend')
