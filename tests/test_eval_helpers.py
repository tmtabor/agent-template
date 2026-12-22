"""The eval gate itself: `run_fixture_dataset` must fail whenever a case did not pass."""

import pytest
from pydantic_ai import Agent
from pydantic_ai.models.test import TestModel
from pydantic_ai.usage import UsageLimits

from agent.logging import configure_logging
from agent.runs import Flow, RunResult
from evals.helpers import run_fixture_dataset


def fixture(name: str, user_input: str, expected: str | None = None) -> dict:
    return {"name": name, "inputs": {"user_input": user_input}, "expected_output": expected}


async def echo(user_input: str) -> RunResult:
    """A run helper that answers with its input, except that "boom" crashes it."""
    if user_input == "boom":
        raise RuntimeError("the agent crashed")
    agent = Agent(TestModel(custom_output_text=user_input), name="echo")
    flow = Flow(UsageLimits())
    return flow.finish((await flow.run(agent, user_input, deps=None)).output)


@pytest.fixture(autouse=True)
def spans():
    configure_logging(include_content=True)  # as evals/conftest.py does: the budgets read spans


async def test_cases_that_all_pass_pass_the_gate():
    await run_fixture_dataset("ok", [fixture("a", "hello", "hello"), fixture("b", "bye")], echo)


async def test_a_wrong_answer_fails_the_gate():
    with pytest.raises(AssertionError, match="ContainsExpected"):
        await run_fixture_dataset("wrong", [fixture("a", "hello", "goodbye")], echo)


async def test_a_case_that_crashes_fails_the_gate_even_if_every_other_case_passed():
    """A crashed case is missing from the report's averages, which once let it through."""
    cases = [fixture("fine", "hello", "hello"), fixture("crashes", "boom")]
    with pytest.raises(AssertionError, match="1 task failure"):
        await run_fixture_dataset("crash", cases, echo)
