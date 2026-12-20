"""Example job models module: `src/call_summary/models.py`.

Every pydantic data model the `call_summary` job uses is defined here, and only
here. The facade (`job_module_example.py`), the pure helpers in `etl/` and
`inference/`, and the tests all import from this module. "Models" means data
models, not AI/ML models.

Rules for this module:

* Pydantic models (plus the enums their fields use) only: no I/O, no business
  logic, no functions that do work
* Every model is frozen. To "change" one, build a new one with
  `model.model_copy(update={...})`
* Each model gets its own frozen `ConfigDict` instead of inheriting from a
  shared base class (composition over inheritance)
"""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict

FROZEN = ConfigDict(frozen=True)


# ---------------------------------------------------------------------------
# Enums used by model fields
# ---------------------------------------------------------------------------


class RunState(StrEnum):
    """Lifecycle states written to the run's status file."""

    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"


# ---------------------------------------------------------------------------
# Job settings and run status
# ---------------------------------------------------------------------------


class JobSettings(BaseModel):
    """Job-specific settings, validated from `AppConfig.settings`."""

    model_config = FROZEN

    bucket: str
    output_prefix: str = ""
    run_id: str
    model_name: str
    max_concurrency: int = 8


class JobStatus(BaseModel):
    """Contents of the status file that downstream consumers poll."""

    model_config = FROZEN

    state: RunState
    run_id: str
    started_at: str
    completed_at: str | None = None
    output_keys: tuple[str, ...] = ()
    failed_count: int = 0
    error: str | None = None


# ---------------------------------------------------------------------------
# Domain records, in pipeline order
# ---------------------------------------------------------------------------


class Transcript(BaseModel):
    """One customer phone call transcript, as pulled from the warehouse."""

    model_config = FROZEN

    transcript_id: str
    call_started_at: str
    text: str


class SummaryPayload(BaseModel):
    """One request to the LLM API."""

    model_config = FROZEN

    transcript_id: str
    model_name: str
    system_prompt: str
    user_prompt: str


class LLMResponse(BaseModel):
    """The LLM API's answer to one `SummaryPayload`."""

    model_config = FROZEN

    transcript_id: str
    text: str


class SendFailure(BaseModel):
    """A payload the LLM API rejected, kept for the run's failure report."""

    model_config = FROZEN

    transcript_id: str
    reason: str


class CallSummary(BaseModel):
    """The parsed, validated summary written to the output store."""

    model_config = FROZEN

    transcript_id: str
    summary: str
    action_items: tuple[str, ...] = ()
