from typing import Any

import pytest

from streamforge.pipeline import AsyncPipeline
from streamforge.retry import RetryPolicy


async def normalize_email(item: dict[str, Any]) -> dict[str, Any]:
    return {**item, "email": item["email"].strip().lower()}


@pytest.mark.asyncio
async def test_pipeline_processes_items() -> None:
    pipeline = AsyncPipeline([normalize_email], workers=2)

    results = await pipeline.run(
        [
            {"id": "1", "email": " TEST@Example.com "},
            {"id": "2", "email": " PERSON@Example.com "},
        ]
    )

    assert sorted(item["email"] for item in results) == ["person@example.com", "test@example.com"]
    assert pipeline.metrics.received == 2
    assert pipeline.metrics.processed == 2
    assert pipeline.metrics.failed == 0


@pytest.mark.asyncio
async def test_pipeline_retries_transient_failure() -> None:
    calls = 0

    async def flaky_stage(item: dict[str, Any]) -> dict[str, Any]:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise TimeoutError("temporary upstream failure")
        return item

    pipeline = AsyncPipeline([flaky_stage], workers=1, retry_policy=RetryPolicy(attempts=2))

    assert await pipeline.run([{"id": "1"}]) == [{"id": "1"}]
    assert pipeline.metrics.retried == 1


@pytest.mark.asyncio
async def test_pipeline_records_permanent_failure() -> None:
    async def broken_stage(item: dict[str, Any]) -> dict[str, Any]:
        raise ValueError("bad payload")

    pipeline = AsyncPipeline([broken_stage], workers=1, retry_policy=RetryPolicy(attempts=1))

    assert await pipeline.run([{"id": "1"}]) == []
    assert pipeline.metrics.failed == 1

