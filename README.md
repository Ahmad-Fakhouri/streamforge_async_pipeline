# StreamForge Async Pipeline

StreamForge is an asyncio ingestion pipeline with bounded queues, retries, composable processing stages, and simple metrics. It processes independent records concurrently while limiting how much work can wait in memory.

## Features

- Async worker pool with bounded backpressure.
- Retry policy for transient failures.
- Stage functions that are easy to test independently.
- Metrics for received, processed, failed, and retried records.
- Runnable demo, Dockerfile, CI, linting, type checking, and tests.

## Technology Choices

- **asyncio** supports concurrent I/O without creating a thread for every record.
- **asyncio.Queue** coordinates producers and workers; its bounded size provides backpressure.
- **Async stage callables** keep transformations small and composable.
- **RetryPolicy** separates retry behavior from data-processing logic.
- **Docker** provides a repeatable runtime, while GitHub Actions runs automated checks.

## Quick Start

```bash
python -m pip install -e ".[dev]"
python examples/run_pipeline.py
pytest
```

## Docker

```bash
docker build -t streamforge .
docker run --rm streamforge
```

## Processing Model

1. Input records are placed on the bounded queue.
2. Worker coroutines consume records concurrently.
3. Each record passes through every configured stage.
4. Transient failures are retried according to the configured policy.
5. Processed, failed, and retried counters expose the pipeline outcome.

Production adapters could connect the same processing stages to Kafka, SQS, PostgreSQL, or object storage.
