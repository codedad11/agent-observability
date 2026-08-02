"""Tests for agent-observability (offline, in-memory tracer)."""

from __future__ import annotations

from agent_obs import Tracer


def test_trace_and_span_recording():
    tracer = Tracer()
    trace_id = tracer.start_trace()

    parent = tracer.start_span("agent.step", trace_id=trace_id, attributes={"step": 1})
    child = tracer.start_span("llm.call", trace_id=trace_id, parent_id=parent.id)
    child.attributes["tokens"] = 120
    child.finish()
    parent.finish()

    summary = tracer.summary(trace_id)
    assert summary["trace_id"] == trace_id
    assert summary["span_count"] == 3  # root + agent.step + llm.call
    assert summary["total_tokens"] == 120


def test_log_llm_call():
    tracer = Tracer()
    trace_id = tracer.start_trace()
    span = tracer.log_llm_call(
        trace_id=trace_id,
        provider="mock",
        model="mock-model",
        tokens=50,
        latency_ms=250.0,
    )
    assert span.attributes["provider"] == "mock"
    assert span.attributes["tokens"] == 50
    assert span.attributes["latency_ms"] == 250.0
    assert span.duration_ms is not None


def test_get_trace():
    tracer = Tracer()
    trace_id = tracer.start_trace()
    tracer.start_span("x", trace_id=trace_id)
    trace = tracer.get_trace(trace_id)
    assert trace is not None
    assert trace.id == trace_id
    assert tracer.get_trace("nonexistent") is None
