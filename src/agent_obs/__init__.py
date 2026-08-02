"""Agent Observability & Tracing.

Offline-first scaffold: record LLM spans, build trace trees, track tokens
and latency, and query traces for debugging multi-step agent runs.
"""

from .tracer import Tracer, Span, Trace

__all__ = ["Tracer", "Span", "Trace"]
__version__ = "0.1.0"
