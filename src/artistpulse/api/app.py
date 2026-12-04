"""FastAPI routes and static frontend serving for ArtistPulse."""

from __future__ import annotations

import tempfile
from pathlib import Path, PurePosixPath

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool

from artistpulse.api.schemas import AudioAnalysisResponse, ModelStatus
from artistpulse.api.service import (
    AnalysisServiceProtocol,
    AudioAnalysisService,
    InvalidAudioError,
)
from artistpulse.utils.config import find_project_root


def _safe_filename(value: str | None) -> str:
    normalized = (value or "").replace("\\", "/")
    return PurePosixPath(normalized).name


def create_app(
    service: AnalysisServiceProtocol | None = None,
    project_root: Path | None = None,
) -> FastAPI:
    """Build the app with injectable analysis service for isolated tests."""
    root = project_root or find_project_root()
    analyzer = service or AudioAnalysisService(project_root=root)
    policy = analyzer.upload_policy
    web_root = root / "web"

    app = FastAPI(title="ArtistPulse API", version="1.0")
    app.state.analysis_service = analyzer
    app.state.upload_max_bytes = int(policy["max_bytes"])
    app.state.supported_extensions = tuple(policy["supported_extensions"])

    app.mount("/assets", StaticFiles(directory=str(web_root)), name="assets")

    @app.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(web_root / "index.html")

    @app.get("/api/v1/status", response_model=ModelStatus)
    def get_status() -> dict:
        return analyzer.status()

    @app.get("/api/v1/health")
    def get_health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/v1/analyze", response_model=AudioAnalysisResponse)
    async def analyze(file: UploadFile = File(...)) -> dict:
        filename = _safe_filename(file.filename)
        extension = Path(filename).suffix.lower()
        if not filename or extension not in app.state.supported_extensions:
            raise HTTPException(
                status_code=415,
                detail=(
                    "Unsupported audio format. Upload WAV, MP3, FLAC, or OGG audio."
                ),
            )

        try:
            with tempfile.TemporaryDirectory(prefix="artistpulse-upload-") as directory:
                temp_path = Path(directory) / f"upload{extension}"
                size = 0
                with temp_path.open("wb") as output:
                    while chunk := await file.read(1024 * 1024):
                        size += len(chunk)
                        if size > app.state.upload_max_bytes:
                            raise HTTPException(
                                status_code=413,
                                detail="Audio upload exceeds the configured size limit.",
                            )
                        output.write(chunk)

                if size == 0:
                    raise HTTPException(
                        status_code=422,
                        detail="The uploaded audio file is empty.",
                    )

                try:
                    return await run_in_threadpool(
                        analyzer.analyze_file,
                        temp_path,
                        filename,
                    )
                except InvalidAudioError as exc:
                    raise HTTPException(status_code=422, detail=str(exc)) from exc
        finally:
            await file.close()

    return app


app = create_app()
