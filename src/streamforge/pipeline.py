from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Iterable
from typing import Any, TypeAlias

from streamforge.metrics import PipelineMetrics
from streamforge.retry import RetryPolicy

Payload: TypeAlias = dict[str, Any]
Stage: TypeAlias = Callable[[Payload], Awaitable[Payload]]


class AsyncPipeline:
    def __init__(
        self,
        stages: Iterable[Stage],
        *,
        workers: int = 4,
        queue_size: int = 100,
        retry_policy: RetryPolicy | None = None,
    ) -> None:
        if workers < 1:
            raise ValueError("workers must be at least 1")

        self._stages = tuple(stages)
        self._workers = workers
        self._queue: asyncio.Queue[Payload | None] = asyncio.Queue(maxsize=queue_size)
        self._retry_policy = retry_policy or RetryPolicy()
        self.metrics = PipelineMetrics()

    async def run(self, items: Iterable[Payload]) -> list[Payload]:
        output: list[Payload] = []
        output_lock = asyncio.Lock()

        async def worker() -> None:
            while True:
                item = await self._queue.get()
                try:
                    if item is None:
                        return

                    processed = await self._process_with_retries(item)
                    async with output_lock:
                        output.append(processed)
                    self.metrics.processed += 1
                except Exception:
                    self.metrics.failed += 1
                finally:
                    self._queue.task_done()

        tasks = [asyncio.create_task(worker()) for _ in range(self._workers)]

        for item in items:
            self.metrics.received += 1
            await self._queue.put(item)

        for _ in range(self._workers):
            await self._queue.put(None)

        await self._queue.join()
        await asyncio.gather(*tasks)
        return output

    async def _process_with_retries(self, item: Payload) -> Payload:
        attempt = 1
        while True:
            try:
                current = item
                for stage in self._stages:
                    current = await stage(current)
                return current
            except Exception:
                if not self._retry_policy.should_retry(attempt):
                    raise
                self.metrics.retried += 1
                attempt += 1
                await asyncio.sleep(self._retry_policy.delay_seconds)

