import logging
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    OpenAIError,
    RateLimitError,
)
from pydantic import ValidationError
from src.config.config import settings
from src.utils.exceptions import LLMError, LLMRateLimitError, LLMTimeoutError
from src.utils.prompt import SYSTEM_PROMPT, build_user_message
from src.utils.quotes import remove_unknown_quotes
from src.utils.schemas.summary import SummaryResponse

logger = logging.getLogger(__name__)

# повторные попытки отключены 
# (их будет делать сам пользователь, если что-то пошло не так)
client = AsyncOpenAI(
    api_key=settings.openrouter_api_key.get_secret_value(),
    base_url=settings.llm_base_url,
    timeout=settings.llm_timeout_seconds,
    max_retries=0,
)


def _parse(
    content: str
) -> SummaryResponse:
    """
        Парсим ответ LLM в объект нашей схемы
        (нас интересует только JSON часть -> остальное игнорируем)
    """
    start, end = content.find("{"), content.rfind("}")
    return SummaryResponse.model_validate_json(content[start:end + 1])


async def summarize(
    text: str
) -> SummaryResponse:
    """
        Отправляем модели исходный текст для расшфровки и наш промт
        + получаем итоговый результат
    """
    try:
        response = await client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_message(text)},
            ],
            response_format={"type": "json_object"},
            # ставим 0 температуру 
            # т.к. мы хотим извлекать из встречу конкретную\четкую информацию
            temperature=0,
            max_tokens=10000,
        )
        
    # обрабатываем ошибки и пробрасываем их в наши исключения
    except APITimeoutError as error:
        raise LLMTimeoutError() from error
    
    except RateLimitError as error:
        raise LLMRateLimitError() from error
    
    except APIStatusError as error:
        # 401: неверный ключ
        # 402: закончились деньги на аккаунте
        logger.warning("LLM вернула статус %s", error.status_code)
        raise LLMError() from error
    
    except APIConnectionError as error:
        logger.warning("Нет соединения с LLM")
        raise LLMError() from error
    
    except OpenAIError as error:
        logger.warning("Ошибка LLM: %s", type(error).__name__)
        raise LLMError() from error

    # если модель вернула пустой ответ или обрезанный, то считаем это ошибкой
    choice = response.choices[0] if response.choices else None
    if choice is None or not choice.message.content or choice.finish_reason == "length":
        logger.warning("LLM вернула пустой или обрезанный ответ")
        raise LLMError()

    try:
        result = _parse(choice.message.content)
    except ValidationError as error:
        # саму ошибку не логируем, т.к. в ней может быть текст встречи
        logger.warning("Ответ LLM не соответствует схеме")
        raise LLMError() from error

    return remove_unknown_quotes(result, text)
