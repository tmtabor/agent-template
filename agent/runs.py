"""What every `run_*` helper returns: the output plus the evidence of how it was produced.

A run helper used to return only the validated output and throw away what Pydantic AI had
already computed — usage, messages, per-step detail. `RunResult` keeps it, uniformly: a
single agent is a one-step run, a router or pipeline a several-step run, and callers always
write `(await run_x(...)).output`. Moving an agent from one shape to the other never changes
a call site.

    result = await run_router("I was charged twice")
    result.output        # the run's own output (for flows, built in code from the steps)
    result.usage         # total usage across every step
    result.steps         # [Step(agent="router.classifier", result=<AgentRunResult>), ...]
    result.steps[0].result   # the native Pydantic AI result, untouched

`Flow` builds a `RunResult`: it owns the shared usage and limits, runs agents through them,
and records each step. Use it in your own run helpers; `examples/` shows the shapes.
"""

from __future__ import annotations

import math
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from pydantic_ai import Agent
from pydantic_ai.agent import AgentRunResult
from pydantic_ai.messages import ModelMessage
from pydantic_ai.usage import RunUsage, UsageLimits

from agent.config import settings


@dataclass
class Step:
    """One agent run within a flow."""

    agent: str  # the agent's label (its `name`, see agent_label in agent/logging.py)
    result: AgentRunResult[Any]  # the native Pydantic AI result, untouched


@dataclass
class RunResult[OutputT]:
    """The output of a run helper, with every step that produced it."""

    output: OutputT
    steps: list[Step]
    # One RunUsage shared by every step, so this is the total. It is stored rather than
    # summed from the steps, which all point at the same object and would be counted twice.
    usage: RunUsage = field(default_factory=RunUsage)

    def all_messages(self) -> list[ModelMessage]:
        """Every step's messages, in step order."""
        return [message for step in self.steps for message in step.result.all_messages()]


class Flow:
    """Runs agents against one shared budget and records each as a step.

        flow = Flow(USAGE_LIMITS)
        classified = await flow.run(classifier, user_input, deps=deps)
        answered = await flow.run(specialist, user_input, deps=deps)
        return flow.finish(RouterOutput(...))

    `limits` bounds the whole flow, not each call: every run draws on the same `RunUsage`.
    Steps are recorded as they complete, so parallel steps (asyncio.gather) appear in
    completion order. A run that raises records nothing.

    `timeout` bounds the whole flow too, in seconds from its creation: the step running when it
    passes is cancelled and raises `RunTimedOut`, as does any step started later. It defaults to
    `settings.run_timeout` (AGENT_RUN_TIMEOUT); pass `math.inf` for no limit. Agents that a tool
    runs inherit the deadline. Your own code between steps is not interrupted; wrap a wait that
    should not count, such as a person deciding, in `with flow.paused():`.
    """

    def __init__(self, limits: UsageLimits, *, timeout: float | None = None) -> None:
        if timeout is None:
            timeout = settings.run_timeout
        self._deadline = math.inf if timeout is None else time.monotonic() + timeout
        self.limits = limits
        self.usage = RunUsage()
        self.steps: list[Step] = []

    def remaining_time(self) -> float | None:
        """Seconds left before the flow times out (never negative), or None if it has no limit."""
        if self._deadline == math.inf:
            return None
        return max(self._deadline - time.monotonic(), 0.0)

    @contextmanager
    def paused(self) -> Iterator[None]:
        """Stop the clock while waiting on something that is not the agent's work."""
        started = time.monotonic()
        try:
            yield
        finally:
            self._deadline += time.monotonic() - started

    async def run[DepsT, OutT](
        self, agent: Agent[DepsT, OutT], prompt: str | None, *, deps: DepsT, **kwargs: Any
    ) -> AgentRunResult[OutT]:
        """Run `agent` on `prompt` within this flow's budget and time, and record the step.

        `prompt` may be None when resuming a run from message history (for example after a human
        approved a deferred tool call). Extra keyword arguments (`message_history=`,
        `deferred_tool_results=`, …) go to `Agent.run`.
        """
        result = await agent.run(
            prompt,
            deps=deps,
            usage=self.usage,
            usage_limits=self.limits,
            timeout=self.remaining_time(),
            **kwargs,
        )
        self.steps.append(Step(agent=agent.name or "agent", result=result))
        return result

    def finish[OutputT](self, output: OutputT) -> RunResult[OutputT]:
        """Close the flow with its output."""
        return RunResult(output=output, steps=list(self.steps), usage=self.usage)
