# Architecture

StreamForge is built around three ideas:

- `AsyncPipeline`: owns workers, queueing, and orchestration.
- `Stage`: an async callable that transforms one payload.
- `RetryPolicy`: controls attempts and delay without leaking retry code into stages.

The queue accepts `None` as a sentinel to stop workers after all records are submitted. A production version could replace the in-memory queue with a broker while keeping stage behavior unchanged.

## Extension Ideas

- Add structured logging and OpenTelemetry spans.
- Support dead-letter sinks for failed payloads.
- Add per-stage timing metrics.
- Load stage graphs from configuration.

