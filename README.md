# agent-observability

Agent observability and tracing: spans, traces, LLM call logging, and token/latency tracking.

> Pilot project — offline-first in-memory tracer. No backend required to run the tests.

## Concepts

- **Trace**: a top-level execution (e.g., one agent run), identified by a trace ID.
- **Span**: a timed operation within a trace (e.g., an LLM call, a tool use), with optional parent spans forming a tree.
- **Attributes**: key-value metadata on spans (provider, model, tokens, latency).

## Install

```bash
pip install -e .
```

## Quick start

```python
from agent_obs import Tracer

tracer = Tracer()
trace_id = tracer.start_trace()

span = tracer.log_llm_call(
    trace_id=trace_id,
    provider="mock",
    model="mock-model",
    tokens=120,
    latency_ms=340.0,
)

print(tracer.summary(trace_id))
# {'trace_id': '...', 'span_count': 2, 'total_duration_ms': ..., 'total_tokens': 120}
```

## Run tests

```bash
pip install pytest
pytest
```

## Roadmap

- Persistent storage (SQLite / Postgres / ClickHouse)
- HTTP API to ingest and query traces
- Web dashboard (trace waterfall view)
- OpenTelemetry / Langfuse compatibility layer
