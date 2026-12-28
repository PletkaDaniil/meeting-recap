from fastapi import APIRouter
from src.utils.llm import summarize
from src.utils.schemas.summary import SummaryRequest, SummaryResponse

router = APIRouter(prefix="/api")


@router.post("/summarize", response_model=SummaryResponse)
async def create_summary(
    request: SummaryRequest
) -> SummaryResponse:
    """
        Создаем краткий итог встречи
    """
    return await summarize(request.text)
