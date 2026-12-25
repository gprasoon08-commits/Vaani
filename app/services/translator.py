import httpx
from sarvamai.core import ApiError

from app.services.sarvam import ProviderError, check_language, get_client


async def translate(text: str, source: str, target: str) -> str:
    check_language(source)
    check_language(target)
    if len(text) > 2000:
        raise ValueError("Translation input cannot exceed 2000 characters.")
    if not text.strip() or source == target:
        return text

    client = get_client()
    try:
        response = await client.text.translate(
            input=text,
            source_language_code=source,
            target_language_code=target,
            model="sarvam-translate:v1",
            mode="formal",
        )
    except ApiError as error:
        raise ProviderError.from_api_error(error) from None
    except httpx.TimeoutException:
        raise ProviderError("Sarvam translation timed out.", 504) from None
    except httpx.RequestError:
        raise ProviderError("Could not reach Sarvam.", 502) from None
    return response.translated_text
