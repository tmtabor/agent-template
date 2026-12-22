"""AGENT_RUN_TIMEOUT: a run that takes too long is stopped, however many steps it has."""

import asyncio
import math
from contextlib import ExitStack

import pytest
from pydantic_ai import Agent, RunContext
from pydantic_ai.exceptions import RunTimedOut, UnexpectedModelBehavior
from pydantic_ai.messages import ModelResponse, TextPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import UsageLimits

from agent import runs
from agent.config import Settings, settings
from agent.runs import Flow
from tests.agent_finder import module_agents
from tests.examples_support import example_ids, import_example


class Clock:
    """Stands in for the `time` module in agent/runs.py, so tests can let hours pass at once."""

    now = 1000.0

    def monotonic(self) -> float:
        return self.now


@pytest.fixture
def clock(monkeypatch) -> Clock:
    clock = Clock()
    monkeypatch.setattr(runs, "time", clock)
    return clock


def configure(monkeypatch, run_timeout: float | None) -> None:
    monkeypatch.setattr(runs, "settings", settings.model_copy(update={"run_timeout": run_timeout}))


async def hang(messages, info) -> ModelResponse:
    await asyncio.sleep(30)
    raise UnexpectedModelBehavior("the time limit did not stop this request")


def quick() -> Agent:
    return Agent(TestModel(custom_output_text="hello"), name="quick")


def slow() -> Agent:
    return Agent(FunctionModel(hang), name="slow")


# --- The setting ---


def test_runs_are_limited_by_default():
    assert Settings.model_fields["run_timeout"].default == 600


def test_the_limit_is_read_from_the_environment_and_empty_turns_it_off(monkeypatch):
    monkeypatch.setenv("AGENT_RUN_TIMEOUT", "45")
    assert Settings().run_timeout == 45
    monkeypatch.setenv("AGENT_RUN_TIMEOUT", "")
    assert Settings().run_timeout is None


@pytest.mark.parametrize("bad", ["0", "-5", "inf"])
def test_a_limit_that_makes_no_sense_is_rejected(monkeypatch, bad):
    monkeypatch.setenv("AGENT_RUN_TIMEOUT", bad)
    with pytest.raises(ValueError, match="run_timeout"):
        Settings()


# --- Flow ---


def test_a_flow_takes_its_limit_from_the_setting_unless_given_one(monkeypatch, clock):
    configure(monkeypatch, 45)
    assert Flow(UsageLimits()).remaining_time() == 45
    assert Flow(UsageLimits(), timeout=5).remaining_time() == 5
    assert Flow(UsageLimits(), timeout=math.inf).remaining_time() is None
    configure(monkeypatch, None)
    assert Flow(UsageLimits()).remaining_time() is None


async def test_a_flow_without_a_limit_runs():
    flow = Flow(UsageLimits(), timeout=math.inf)
    assert (await flow.run(quick(), "a", deps=None)).output == "hello"


async def test_a_hanging_step_is_cancelled_and_not_recorded():
    flow = Flow(UsageLimits(), timeout=0.05)
    with pytest.raises(RunTimedOut):
        await flow.run(slow(), "a", deps=None)
    assert flow.steps == []


async def test_the_steps_share_one_deadline(clock):
    flow = Flow(UsageLimits(), timeout=60)
    await flow.run(quick(), "a", deps=None)
    clock.now += 40
    assert flow.remaining_time() == 20
    await flow.run(quick(), "b", deps=None)
    clock.now += 40
    assert flow.remaining_time() == 0
    with pytest.raises(RunTimedOut):
        await flow.run(quick(), "c", deps=None)
    assert flow.usage.requests == 2  # the late step never reached a model


async def test_paused_time_does_not_count_even_if_the_wait_fails(clock):
    flow = Flow(UsageLimits(), timeout=60)
    with flow.paused():
        clock.now += 3600
    with pytest.raises(LookupError), flow.paused():
        clock.now += 3600
        raise LookupError
    assert flow.remaining_time() == 60


async def test_an_agent_run_by_a_tool_inherits_the_deadline():
    worker, boss = slow(), Agent(TestModel(), name="boss")

    @boss.tool
    async def delegate(ctx: RunContext) -> str:
        return (await worker.run("x")).output  # no timeout of its own

    with pytest.raises(RunTimedOut):
        await Flow(UsageLimits(), timeout=0.1).run(boss, "a", deps=None)


async def test_a_model_that_answers_in_time_is_unaffected():
    async def respond(messages, info) -> ModelResponse:
        await asyncio.sleep(0.01)
        return ModelResponse(parts=[TextPart("ok")])

    flow = Flow(UsageLimits(), timeout=30)
    assert (await flow.run(Agent(FunctionModel(respond)), "a", deps=None)).output == "ok"


# --- Every example ---


@pytest.mark.parametrize("example", example_ids())
async def test_an_example_whose_model_hangs_is_stopped(example, monkeypatch):
    if example.name == "temporal":
        pytest.skip("its workflow has a time limit of its own, tested with the example")
    module = import_example(example, running=True)
    configure(monkeypatch, 0.1)
    with ExitStack() as stack:
        for agent in module_agents(module):
            stack.enter_context(agent.override(model=FunctionModel(hang)))
        async with asyncio.timeout(10):
            if example.name == "guardrails":  # reports a blocked request rather than raising
                result = await module.run_guarded(example.smoke_input)
                assert result.output.blocked_by == "budget"
            else:
                with pytest.raises(RunTimedOut):
                    await getattr(module, example.run)(example.smoke_input)
