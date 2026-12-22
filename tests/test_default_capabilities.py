"""default_capabilities(): what every agent does when its model provider fails.

Driven by scripted models that fail a set number of times, with the waits between attempts removed.
"""

import pytest
from pydantic_ai import Agent
from pydantic_ai.capabilities import (
    Caching,
    ModelFallback,
    RaiseContentFilterError,
    RetryOnModelErrors,
    retry_on_model_errors,
)
from pydantic_ai.exceptions import (
    ContentFilterError,
    FallbackExceptionGroup,
    ModelRequestRejectedError,
    ModelUnavailableError,
)
from pydantic_ai.messages import ModelResponse, TextPart
from pydantic_ai.models.function import FunctionModel

from agent import capabilities
from agent.capabilities import default_capabilities
from agent.config import Settings, settings
from tests.agent_finder import module_agents
from tests.examples_support import example_ids, import_example

ATTEMPTS = 3  # on one model: the first try and two more


class Scripted:
    """A model that raises `error` for its first `failures` requests, then answers with its name."""

    def __init__(
        self, name: str, failures: int = 0, error: Exception | None = None, reply: str = "stop"
    ):
        self.calls = 0

        def respond(messages, info) -> ModelResponse:
            self.calls += 1
            if self.calls <= failures:
                raise error or ModelUnavailableError(name, "the provider is down")
            return ModelResponse(parts=[TextPart(name)], finish_reason=reply)

        self.model = FunctionModel(respond, model_name=name)


@pytest.fixture(autouse=True)
def waits(monkeypatch) -> list[float]:
    """The waits between attempts, recorded instead of slept."""
    waited: list[float] = []

    async def record(delay: float) -> None:
        waited.append(delay)

    monkeypatch.setattr(retry_on_model_errors, "_agent_graph_sleep", record)
    return waited


def use_fallback(monkeypatch, model) -> None:
    configured = settings.model_copy(update={"fallback_model": model})
    monkeypatch.setattr(capabilities, "settings", configured)


async def ask(model) -> str:
    return (await Agent(model, capabilities=default_capabilities()).run("hi")).output


async def test_a_brief_outage_is_ridden_out(waits):
    primary = Scripted("primary", failures=ATTEMPTS - 1)
    assert await ask(primary.model) == "primary"
    assert primary.calls == ATTEMPTS and len(waits) == ATTEMPTS - 1


async def test_a_long_outage_raises_the_providers_error_after_three_attempts():
    primary = Scripted("primary", failures=99)
    with pytest.raises(ModelUnavailableError):
        await ask(primary.model)
    assert primary.calls == ATTEMPTS


async def test_a_rejected_request_is_not_retried(waits):
    """Trying a bad request again would only fail again."""
    primary = Scripted("primary", 99, ModelRequestRejectedError("primary", "bad request"))
    with pytest.raises(ModelRequestRejectedError):
        await ask(primary.model)
    assert primary.calls == 1 and waits == []


async def test_the_fallback_answers_once_the_first_model_has_used_up_its_attempts(monkeypatch):
    primary, second = Scripted("primary", failures=99), Scripted("second")
    use_fallback(monkeypatch, second.model)
    assert await ask(primary.model) == "second"
    assert (primary.calls, second.calls) == (ATTEMPTS, 1)


async def test_the_fallback_is_not_asked_when_the_first_model_recovers(monkeypatch):
    primary, second = Scripted("primary", failures=1), Scripted("second")
    use_fallback(monkeypatch, second.model)
    assert await ask(primary.model) == "primary"
    assert second.calls == 0


async def test_when_both_models_fail_both_errors_are_reported(monkeypatch):
    primary, second = Scripted("primary", failures=99), Scripted("second", failures=99)
    use_fallback(monkeypatch, second.model)
    with pytest.raises(FallbackExceptionGroup) as raised:
        await ask(primary.model)
    assert (primary.calls, second.calls) == (ATTEMPTS, ATTEMPTS)
    assert {error.model_name for error in raised.value.exceptions} == {"primary", "second"}


async def test_a_refusal_raises_and_is_never_put_to_the_fallback(monkeypatch):
    """Pydantic AI's own default falls back on a refusal; the template's callers expect the error."""
    primary, second = Scripted("primary", reply="content_filter"), Scripted("second")
    use_fallback(monkeypatch, second.model)
    with pytest.raises(ContentFilterError):
        await ask(primary.model)
    assert (primary.calls, second.calls) == (1, 0)


def test_there_is_no_fallback_unless_one_is_set(monkeypatch):
    assert not any(isinstance(c, ModelFallback) for c in default_capabilities())
    use_fallback(monkeypatch, "test")
    assert any(isinstance(c, ModelFallback) for c in default_capabilities())


# --- The setting ---


def test_the_fallback_is_off_by_default_and_an_empty_value_turns_it_off(monkeypatch):
    assert Settings.model_fields["fallback_model"].default is None
    monkeypatch.setenv("AGENT_FALLBACK_MODEL", "")
    assert Settings().fallback_model is None


def test_the_fallback_is_read_from_the_environment(monkeypatch):
    monkeypatch.setenv("AGENT_FALLBACK_MODEL", "test")
    assert Settings().fallback_model == "test"


def test_a_misconfigured_fallback_fails_at_startup_and_names_the_setting(monkeypatch):
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    monkeypatch.setenv("AGENT_FALLBACK_MODEL", "ollama:llama3.3")
    with pytest.raises(ValueError, match="AGENT_FALLBACK_MODEL="):
        Settings()


# --- Every example uses them ---


@pytest.mark.parametrize("example", example_ids())
def test_every_agent_in_an_example_carries_the_defaults(example):
    agents = module_agents(import_example(example))
    assert agents
    for agent in agents:
        kinds = {type(c) for c in agent.root_capability.capabilities}
        assert {RaiseContentFilterError, Caching} <= kinds, agent.name
        # Temporal retries model requests itself; a second layer would multiply the attempts.
        assert (RetryOnModelErrors in kinds) is (example.name != "temporal"), agent.name
