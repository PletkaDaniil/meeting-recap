from src.config.config import settings
from pydantic import BaseModel, Field, field_validator


class SummaryRequest(BaseModel):
    # текст расшифровки встречи, который отправляем на обработку
    text: str

    @field_validator("text")
    @classmethod
    def check_text(cls, value: str) -> str:
        """
            - Убираем пробелы и переносы строк по краям
            - Проверяем, что текст не пустой
            - Ограничиваем длину текста, чтобы не перегружать модель
        """
        value = value.strip()
        if not value:
            raise ValueError("Введите текст встречи")

        if len(value) > settings.max_text_length:
            raise ValueError(f"Текст слишком длинный: максимум {settings.max_text_length} символов")

        return value


class Task(BaseModel):
    # название задачи
    title: str = Field(min_length=1)

    # исполнитель, срок и подтверждающая цитата (если такая нашлась в тексте)
    assignee: str | None = None
    deadline: str | None = None
    quote: str | None = None


class SummaryResponse(BaseModel):
    # краткий итог встречи + список поставленных задач
    summary: str = Field(min_length=1)
    tasks: list[Task]
