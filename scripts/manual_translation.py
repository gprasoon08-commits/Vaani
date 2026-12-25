"""Run explicitly with python -m scripts.manual_translation from the repo root."""

import asyncio
from itertools import permutations

from app.services.sarvam import ProviderError, close_client, get_client
from app.services.translator import translate

SAMPLES = {
    "te-IN": "ఈ రోజు మీరు ఎలా ఉన్నారు?",
    "hi-IN": "आज आप कैसे हैं?",
    "en-IN": "How are you today?",
}


async def main() -> int:
    failures = 0
    try:
        get_client()  # Check configuration once before starting the six requests.
        for source, target in permutations(SAMPLES, 2):
            try:
                result = await translate(SAMPLES[source], source, target)
                print(f"{source} -> {target}: {result}")
            except ProviderError as error:
                failures += 1
                print(f"{source} -> {target}: {error.status_code} {error}")
    except ProviderError as error:
        print(error)
        return 1
    finally:
        await close_client()
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
