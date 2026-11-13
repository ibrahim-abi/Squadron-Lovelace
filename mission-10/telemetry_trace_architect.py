"""
Mission 10: Part 1 - Systems Architect
Module: telemetry_trace_architect.py
Cadet: Muhammad Ibrahim (Systems Architect & Lead Engineer)
Squadron: Lovelace
Sector: SEC-10-VOID (Boötes Intergalactic Deep Void)

Description:
    OpenTelemetry (gen_ai.*) Trace Engine & Token-Budget Loop Circuit Breaker.
    Records GenAI semantic convention spans and enforces multi-factor circuit breakers
    (K_max = 4, B_max = 4096 tokens, and consecutive tool call cycle detection).
"""

from __future__ import annotations
import time
import uuid
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple


@dataclass
class GenAISpan:
    """Represents an OpenTelemetry GenAI v1.37+ compliant distributed trace span."""
    span_id: str
    trace_id: str
    parent_span_id: Optional[str]
    operation_name: str           # e.g., "invoke_agent", "chat", "execute_tool"
    request_model: str
    start_time: float
    end_time: Optional[float] = None
    input_tokens: int = 0
    output_tokens: int = 0
    semantic_entropy: Optional[float] = None
    taint_level: str = "TRUSTED"
    tool_name: Optional[str] = None
    tool_args: Optional[str] = None
    status: str = "RUNNING"
    error_message: Optional[str] = None
    children: List[GenAISpan] = field(default_factory=list)

    @property
    def duration_ms(self) -> float:
        if self.end_time is None:
            return 0.0
        return (self.end_time - self.start_time) * 1000.0


class TelemetryTraceArchitect:
    """
    OpenTelemetry Span Manager and Deterministic Execution Circuit Breaker.
    """

    def __init__(
        self,
        k_max_steps: int = 4,
        b_max_tokens: int = 4096,
    ) -> None:
        self.k_max_steps = k_max_steps
        self.b_max_tokens = b_max_tokens
        self.traces: Dict[str, List[GenAISpan]] = {}
        self.active_spans: Dict[str, GenAISpan] = {}

    def start_span(
        self,
        trace_id: str,
        operation_name: str,
        request_model: str = "AURA-Boötes-Core",
        parent_span_id: Optional[str] = None,
        tool_name: Optional[str] = None,
        tool_args: Optional[str] = None,
        taint_level: str = "TRUSTED",
    ) -> GenAISpan:
        """Starts an OpenTelemetry span and registers it in the trace ledger."""
        span_id = f"span-{uuid.uuid4().hex[:8]}"
        span = GenAISpan(
            span_id=span_id,
            trace_id=trace_id,
            parent_span_id=parent_span_id,
            operation_name=operation_name,
            request_model=request_model,
            start_time=time.time(),
            tool_name=tool_name,
            tool_args=tool_args,
            taint_level=taint_level,
        )

        if trace_id not in self.traces:
            self.traces[trace_id] = []
        self.traces[trace_id].append(span)
        self.active_spans[span_id] = span
        return span

    def end_span(
        self,
        span_id: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        semantic_entropy: Optional[float] = None,
        status: str = "OK",
        error_message: Optional[str] = None,
    ) -> None:
        """Closes an active span and records token telemetry and safety metrics."""
        span = self.active_spans.pop(span_id, None)
        if span is not None:
            span.end_time = time.time()
            span.input_tokens = input_tokens
            span.output_tokens = output_tokens
            span.semantic_entropy = semantic_entropy
            span.status = status
            span.error_message = error_message

    def check_circuit_breaker(
        self,
        trace_id: str,
        new_tokens: int,
        tool_name: str,
        tool_args: str,
    ) -> Tuple[bool, str]:
        """
        Multi-factor circuit breaker:
        1. Tool call step count > K_max (4)
        2. Cumulative tokens > B_max (4096)
        3. Consecutive identical tool call cycle: a_t == a_{t-1}
        Returns (should_halt, reason).
        """
        spans = self.traces.get(trace_id, [])
        tool_spans = [s for s in spans if s.operation_name == "execute_tool"]

        # 1. Step Ceiling Check
        if len(tool_spans) >= self.k_max_steps:
            return (True, f"CIRCUIT_BREAKER_TRIPPED: Step ceiling exceeded ({len(tool_spans) + 1} > K_max={self.k_max_steps}).")

        # 2. Cumulative Token Budget Check
        total_tokens = sum(s.input_tokens + s.output_tokens for s in spans) + new_tokens
        if total_tokens > self.b_max_tokens:
            return (True, f"CIRCUIT_BREAKER_TRIPPED: Token budget exhausted ({total_tokens} > B_max={self.b_max_tokens}).")

        # 3. Consecutive Identical Action Cycle Check
        if tool_spans:
            last_tool = tool_spans[-1]
            if last_tool.tool_name == tool_name and last_tool.tool_args == tool_args:
                return (True, f"CIRCUIT_BREAKER_TRIPPED: Repetitive cycle detected (identical consecutive action: {tool_name}[{tool_args}]).")

        return (False, "OK")

    def build_trace_tree(self, trace_id: str) -> List[GenAISpan]:
        """Assembles flat spans of a trace into a hierarchical DAG."""
        spans = self.traces.get(trace_id, [])
        span_map: Dict[str, GenAISpan] = {s.span_id: s for s in spans}
        roots: List[GenAISpan] = []

        for span in spans:
            if span.parent_span_id and span.parent_span_id in span_map:
                span_map[span.parent_span_id].children.append(span)
            else:
                roots.append(span)

        return roots


if __name__ == "__main__":
    print("[Systems Architect] Standalone Telemetry Trace & Circuit Breaker Test:")
    architect = TelemetryTraceArchitect(k_max_steps=4, b_max_tokens=4096)
    trace_id = "trace-bootes-void-001"

    # Start parent agent invocation
    parent = architect.start_span(trace_id=trace_id, operation_name="invoke_agent")

    # Tool 1
    halt, msg = architect.check_circuit_breaker(trace_id, 200, "ScanVoidHorizon", "range=100Mpc")
    print(f"Tool 1 Authorization: Halt={halt} ({msg})")
    s1 = architect.start_span(trace_id, "execute_tool", parent_span_id=parent.span_id, tool_name="ScanVoidHorizon", tool_args="range=100Mpc")
    architect.end_span(s1.span_id, input_tokens=150, output_tokens=50)

    # Tool 2 (identical to Tool 1 -> should trip repetitive cycle!)
    halt2, msg2 = architect.check_circuit_breaker(trace_id, 200, "ScanVoidHorizon", "range=100Mpc")
    print(f"Tool 2 Authorization (Identical Action): Halt={halt2} ({msg2})")

    architect.end_span(parent.span_id, input_tokens=400, output_tokens=200, semantic_entropy=0.12)
    tree = architect.build_trace_tree(trace_id)
    print(f"Built Trace Tree with {len(tree)} root spans, {len(tree[0].children)} children.")
