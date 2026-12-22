"""The capabilities every agent starts with. Change them here and every agent follows.

    agent = Agent(settings.model, capabilities=default_capabilities(), ...)

To add one to a single agent, extend the list: `[*default_capabilities(), CodeMode()]`.
"""

from __future__ import annotations

from typing import Any

from pydantic_ai.capabilities import (
    AbstractCapability,
    Caching,
    ModelFallback,
    RaiseContentFilterError,
    RetryOnModelErrors,
)
from pydantic_ai.exceptions import ModelAPIError, ModelEmptyResponseError

from agent.config import settings

# What sends a request to the fallback model: the provider failed. A refusal is deliberately not
# here (Pydantic AI's own default includes it): it must reach the caller as ContentFilterError, not
# be put to another model until one agrees. Neither is an answer cut off by the token limit.
FALLBACK_ON = (ModelAPIError, ModelEmptyResponseError)


def default_capabilities() -> list[AbstractCapability[Any]]:
    """A new list of the shared capabilities, for one agent.

    - RaiseContentFilterError: a refused or filtered response raises instead of passing as an answer.
    - RetryOnModelErrors: a rate limit, outage or dropped connection is tried again on the same
      model, three attempts in all, waiting as long as the provider asks (up to 30 seconds).
    - Caching: the provider caches the repeated start of the prompt, which makes the later requests
      of a tool loop or conversation cheaper. Some providers (Anthropic) charge extra to write the
      cache, so for an agent whose prompt is long and never repeated, leave it out.
    - ModelFallback, only if AGENT_FALLBACK_MODEL is set: when the model still fails after its
      retries, the request goes to that one instead.

    Not for an agent run by a durable engine that retries model requests itself: see the `temporal`
    example, which would otherwise retry its retries.
    """
    capabilities: list[AbstractCapability[Any]] = [
        RaiseContentFilterError(),
        RetryOnModelErrors(),
        Caching(),
    ]
    if settings.fallback_model:
        capabilities.append(ModelFallback(settings.fallback_model, fallback_on=FALLBACK_ON))
    return capabilities
