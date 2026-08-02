"""Tracer: spans, traces, LLM call logging, token/latency tracking."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Span:
    id: str
    trace_id: str
    parent_id: Optional[str]
    name: str
    start_time: float
    end_time: Optional[float] = None
    duration_ms: Optional[float] = None
    attributes: dict = field(default_factory=dict)
    events: list[dict] = field(default_factory=list)

    def finish(self) -> None:
        self.end_time = time.time()
        self.duration_ms = (self.end_time - self.start_time) * 1000.0


@dataclass
class Trace:
    id: str
    root_span_id: str
    spans: dict[str, Span] = field(default_factory=dict)

    def add_span(self, span: Span) -> None:
        self.spans[span.id] = span

    def get_span(self, span_id: str) -> Optional[Span]:
        return self.spans.get(span_id)

    def total_duration_ms(self) -> float:
        return sum(s.duration_ms or 0 for s in self.spans.values())

    def total_tokens(self) -> int:
        return sum(s.attributes.get("tokens", 0) for s in self.spans.values())


class Tracer:
    """Records spans and traces. In-memory storage for offline use."""

    def __init__(self):
        self.traces: dict[str, Trace] = {}
        self._current_trace: Optional[Trace] = None

    def start_trace(self, trace_id: Optional[str] = None) -> str:
        tid = trace_id or str(uuid.uuid4())
        root_id = str(uuid.uuid4())
        root = Span(
            id=root_id,
            trace_id=tid,
            parent_id=None,
            name="root",
            start_time=time.time(),
        )
        trace = Trace(id=tid, root_span_id=root_id)
        trace.add_span(root)
        self.traces[tid] = trace
        self._current_trace = trace
        return tid

    def get_trace(self, trace_id: str) -> Optional[Trace]:
        return self.traces.get(trace_id)

    def start_span(
        self,
        name: str,
        trace_id: Optional[str] = None,
        parent_id: Optional[str] = None,
        attributes: dict | None = None,
    ) -> Span:
        trace = self._current_trace
        if trace_id and trace_id in self.traces:
            trace = self.traces[trace_id]
        if trace is None:
            self.start_trace(trace_id)
            trace = self._current_trace

        tid = trace.id if trace else (trace_id or str(uuid.uuid4()))
        if not trace:
            # create a fresh trace
            self.start_trace(tid)
            trace = self._current_trace

        span_id = str(uuid.uuid4())
        span = Span(
            id=span_id,
            trace_id=tid,
            parent_id=parent_id,
            name=name,
            start_time=time.time(),
            attributes=attributes or {},
        )
        trace.add_span(span)
        return span

    def log_llm_call(
        self,
        trace_id: str,
        provider: str,
        model: str,
        tokens: int,
        latency_ms: float,
        parent_span_id: Optional[str] = None,
    ) -> Span:
        span = self.start_span(
            name="llm.call",
            trace_id=trace_id,
            parent_id=parent_span_id,
            attributes={
                "provider": provider,
                "model": model,
                "tokens": tokens,
                "latency_ms": latency_ms,
            },
        )
        span.finish()
        return span

    def summary(self, trace_id: str) -> dict:
        trace = self.get_trace(trace_id)
        if not trace:
            return {}
        return {
            "trace_id": trace_id,
            "span_count": len(trace.spans),
            "total_duration_ms": round(trace.total_duration_ms(), 2),
            "total_tokens": trace.total_tokens(),
        }
