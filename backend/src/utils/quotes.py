import re
from src.utils.schemas.summary import SummaryResponse


def _normalize(value: str) -> str:
    """
        Нормализуем текст для сравнения:
        - оставляем только слова (без пунктуации)
        - приводим к нижнему регистру
        - заменяем ё на е
    """
    words = re.findall(r"\w+", value.lower().replace("ё", "е"))
    return f" {' '.join(words)} "


def remove_unknown_quotes(result: SummaryResponse, text: str) -> SummaryResponse:
    """
        Убираем цитаты, которые модель могла бы по ошибке добавить,
        которых на самом деле нет в исходном тексте
        (заменяем их на None, чтобы не показывать пользователю)
    """
    # нормализуем исходный текст
    source = _normalize(text)

    for task in result.tasks:
        # если цитаты вообще нет, то ничего проверять не нужно
        if task.quote is None:
            continue
        
        # нормализуем теперь имеющуюся цитату
        # и проверяем, а встречается ли она в исходном тексте
        # если нет, то убираем ее из задачи
        quote = _normalize(task.quote)
        if not quote.strip() or quote not in source:
            task.quote = None

    return result
