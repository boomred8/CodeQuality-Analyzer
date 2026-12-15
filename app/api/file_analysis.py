import logging

from fastapi import APIRouter, HTTPException, Request
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile

from app.schemas.analysis import (
    AnalysisResponse,
    AnalyzerName,
    CodeAnalysisRequest,
)
from app.services.analysis_service import (
    AnalysisBusyError,
    analysis_service,
)
from app.services.file_service import (
    FileTooLargeError,
    FileValidationError,
    read_uploaded_source,
    validate_filename,
)

logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api",
    tags=["Analysis"],
)


@router.post(
    "/analyze/file",
    response_model=AnalysisResponse,
    responses={
        400: {"description": "Invalid multipart request"},
        403: {"description": "Forbidden origin"},
        413: {"description": "File too large"},
        415: {"description": "Unsupported media type"},
        422: {"description": "Validation error"},
        429: {"description": "Rate limit exceeded"},
        503: {"description": "Analysis capacity exhausted"},
    },
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["file"],
                        "properties": {
                            "file": {
                                "type": "string",
                                "format": "binary",
                            },
                            "analyzers": {
                                "type": "array",
                                "minItems": 1,
                                "maxItems": 4,
                                "items": {
                                    "type": "string",
                                    "enum": [
                                        item.value
                                        for item in AnalyzerName
                                    ],
                                },
                            },
                        },
                    },
                    "encoding": {
                        "analyzers": {
                            "style": "form",
                            "explode": True,
                        },
                    },
                },
            },
        },
    },
)
async def analyze_file(
    request: Request,
) -> AnalysisResponse:
    """Analyze an uploaded Python source file."""

    try:
        async with request.form(
            max_files=1,
            max_fields=4,
            max_part_size=1024,
        ) as form:

            allowed_fields = {"file", "analyzers"}

            if set(form.keys()) - allowed_fields:
                raise FileValidationError(
                    "Unexpected form fields."
                )

            files = form.getlist("file")

            if (
                len(files) != 1
                or not isinstance(files[0], UploadFile)
            ):
                raise FileValidationError(
                    "Exactly one Python file is required."
                )

            upload = files[0]

            filename = validate_filename(upload.filename)

            selected_analyzers = form.getlist("analyzers")

            if not all(
                isinstance(item, str)
                for item in selected_analyzers
            ):
                raise FileValidationError(
                    "Invalid analyzer selection."
                )

            code = await read_uploaded_source(upload)

            payload: dict[str, object] = {"code": code}

            if selected_analyzers:
                payload["analyzers"] = selected_analyzers

            validated_request = (
                CodeAnalysisRequest.model_validate(payload)
            )

    except FileTooLargeError:
        logger.warning("Uploaded file size limit exceeded.")

        raise HTTPException(
            status_code=413,
            detail="File exceeds the allowed size.",
        ) from None

    except FileValidationError as exc:
        logger.warning("Uploaded file validation failed.")

        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from None

    except ValidationError:
        logger.warning("File analysis input validation failed.")

        raise HTTPException(
            status_code=422,
            detail="Invalid source code or analyzer selection.",
        ) from None

    try:
        response = await run_in_threadpool(
            analysis_service.analyze,
            validated_request,
        )

    except AnalysisBusyError:
        raise HTTPException(
            status_code=503,
            detail="Analysis service is busy. Try again later.",
            headers={"Retry-After": "5"},
        ) from None

    for result in response.results:
        for issue in result.issues:
            issue.filename = filename

    response.filename = filename

    return response
