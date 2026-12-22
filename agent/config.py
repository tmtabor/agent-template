from decimal import Decimal

from dotenv import load_dotenv
from pydantic import Field, field_validator, model_validator
from pydantic_ai.exceptions import UserError
from pydantic_ai.models import infer_model
from pydantic_settings import BaseSettings, SettingsConfigDict

# pydantic-settings' env_file support (below) only populates the Settings
# object, not os.environ — but pydantic-ai's provider classes (AnthropicProvider,
# OpenAIProvider, etc.) read their API key env vars directly via os.getenv(...),
# bypassing Settings entirely. Load .env into os.environ here too, so a key
# set only in .env is visible to those providers. override=False (the
# default) won't clobber real exported env vars.
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Validated at startup: if the selected model's provider requires an API
    key and it is missing, Settings() raises immediately with a clear error
    instead of failing cryptically at the first API call.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        # Agent-specific vars are prefixed (AGENT_MODEL, AGENT_LOG_LEVEL, …) so
        # a generic name like MODEL in the user's shell can't silently change
        # the provider. Fields with an explicit validation_alias are exempt.
        env_prefix="AGENT_",
        # Provider API keys (ANTHROPIC_API_KEY, GOOGLE_API_KEY, OLLAMA_BASE_URL,
        # …) live in .env unprefixed and undeclared here — the provider SDKs
        # read them directly via os.getenv(...). pydantic-settings' dotenv
        # source (unlike its env-var source) doesn't filter by env_prefix, so
        # without "ignore" any such key would trip extra="forbid" (the
        # BaseSettings default) before this class even finishes loading.
        extra="ignore",
    )

    # Model selection — model-agnostic, defaults to Claude Sonnet 5
    model: str = "anthropic:claude-sonnet-5-5"

    # Optional second model (AGENT_FALLBACK_MODEL), used when the first one's provider keeps failing.
    # Pick one from another provider, so that an outage of one does not take out both. Unset by
    # default. See agent/capabilities.py.
    fallback_model: str | None = None

    # Judge model for LLM-as-judge evals. Use a different model from the agent
    # to avoid self-assessment bias, but at least as capable — a weak judge
    # grading a strong agent introduces its own bias. Defaults to Opus 5,
    # a step up from the default agent model (Sonnet 5).
    judge_model: str = "anthropic:claude-opus-5-5"

    # Logfire — optional, falls back to console if not set. Unprefixed:
    # LOGFIRE_TOKEN is the standard name the Logfire SDK and CLI use.
    logfire_token: str | None = Field(default=None, validation_alias="LOGFIRE_TOKEN")

    # Optional spend cap per run in USD (AGENT_COST_LIMIT, e.g. 0.50). Unset by
    # default = no cost limit. Only set it for models Pydantic AI has pricing for:
    # for others (e.g. ollama:) the cost is unknown, the cap can't be enforced, and
    # Pydantic AI warns on every process. The request and token limits in each
    # stub's USAGE_LIMITS apply either way.
    cost_limit: Decimal | None = None

    # Longest a whole run may take, in seconds (AGENT_RUN_TIMEOUT), every step, tool call and retry
    # included. Past it the run is cancelled and raises RunTimedOut. Set it empty for no limit.
    # Flow (agent/runs.py) applies it; `Flow(USAGE_LIMITS, timeout=...)` overrides it for one agent.
    run_timeout: float | None = Field(default=600, gt=0, allow_inf_nan=False)

    # Logfire identity. service_name labels this app's traces — rename it per
    # project. environment (dev/staging/prod) is left unset by default so
    # Logfire falls back to LOGFIRE_ENVIRONMENT instead of this template
    # guessing "development" and mislabelling a production deployment.
    service_name: str = "agent"
    environment: str | None = None

    # Whether traces include prompts, model outputs and tool arguments/results.
    # Handy in development; a data-handling decision in production. Evals force
    # it on regardless — ArgumentCorrectness reads tool arguments from spans.
    log_content: bool = True

    # Logging
    log_level: str = "INFO"

    @field_validator("fallback_model", "run_timeout", mode="before")
    @classmethod
    def empty_means_off(cls, value: object) -> object:
        """`AGENT_FALLBACK_MODEL=` or `AGENT_RUN_TIMEOUT=` turns the feature off."""
        return None if value == "" else value

    @model_validator(mode="after")
    def check_provider_key(self) -> "Settings":
        """Fail fast if the provider of the model, or of the fallback model, is misconfigured.

        Delegates to pydantic_ai's own provider construction instead of a
        hardcoded per-provider list — any provider pydantic_ai supports,
        including ones added in a future pydantic_ai release, is validated
        automatically with no changes needed here. pydantic_ai raises
        UserError naming the exact missing env var (ANTHROPIC_API_KEY,
        GOOGLE_API_KEY, OLLAMA_BASE_URL, …); we just fail fast with it.

        The fallback is checked too, so that a missing key shows up now and not
        in the middle of an outage. The judge model is not: it is used only by
        evals, which require a real key at runtime anyway.
        """
        for variable, model in (
            ("AGENT_MODEL", self.model),
            ("AGENT_FALLBACK_MODEL", self.fallback_model),
        ):
            if model is None:
                continue
            try:
                infer_model(model)
            except UserError as exc:
                raise ValueError(f"{variable}={model!r} is misconfigured: {exc}") from exc
        return self


settings = Settings()
