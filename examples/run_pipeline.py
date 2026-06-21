from __future__ import annotations

import asyncio
from typing import Any

from streamforge.pipeline import AsyncPipeline


async def normalize_email(item: dict[str, Any]) -> dict[str, Any]:
    return {**item, "email": item["email"].strip().lower()}


async def add_domain(item: dict[str, Any]) -> dict[str, Any]:
    return {**item, "domain": item["email"].split("@", maxsplit=1)[1]}


async def main() -> None:
    pipeline = AsyncPipeline([normalize_email, add_domain], workers=2)
    results = await pipeline.run(
        [
            {"id": "1", "email": " Ada@Example.com "},
            {"id": "2", "email": "Grace@Example.org"},
        ]
    )
    print(results)
    print(pipeline.metrics)


if __name__ == "__main__":
    asyncio.run(main())

