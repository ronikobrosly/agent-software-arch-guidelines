"""Example job facade module: `src/call_summary/call_summary.py`.

This file is a reference for how the parent module of a job (the `job_xxx/job_xxx.py`
file in the `*_app_structure.md` trees) should look in a project that follows
`AGENTS.md`. The example is a batch inference app with one job, `call_summary`,
that summarizes customer phone call transcripts with an LLM.

All of the job's pydantic data models (settings, status, payloads, responses,
...) live in a standalone models module, `src/call_summary/models.py`
(see `models_example.py`), and are imported here.

The module has four layers, top to bottom:

1. Errors
2. Pure helpers: deterministic functions with no I/O
3. A manager class composed of the I/O clients it is handed (composition, not
   inheritance). Each step reads the state it needs, builds a new standalone
   object with a pure function, then writes it back to the manager
4. The facade: `run_call_summary(config)`, the only thing `main.py` calls

The pure transformations a job needs (prompt building, response parsing,
feature engineering, ...) live in the job's sub-packages (`inference/`, `etl/`),
and the concrete I/O clients live in `src/io/`. The imports below
point at those modules and are placeholders, so this file is illustrative and
will not run until they point at real modules.
"""

import logging
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime

from src.call_summary.inference.postprocess import parse_summary
from src.call_summary.inference.prompts import build_summary_payload
from src.call_summary.models import (
    CallSummary,
    JobSettings,
    JobStatus,
    LLMResponse,
    RunState,
    SendFailure,
    SummaryPayload,
    Transcript,
)
from src.config import AppConfig
from src.io.call_llm_api import LLMApiClient
from src.io.query_snowflake import SnowflakeTranscriptSource
from src.io.write_predictions import S3OutputStore

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------


class IncompleteInferenceError(RuntimeError):
    """Raised when some payloads were rejected, after the successful output is written."""

    def __init__(self, failures: Sequence[SendFailure], total_count: int) -> None:
        self.failures = tuple(failures)
        self.total_count = total_count
        super().__init__(
            f"{len(self.failures)} of {total_count} payload(s) were rejected by the LLM API"
        )


# ---------------------------------------------------------------------------
# Pure helpers (deterministic, no I/O)
# ---------------------------------------------------------------------------


def build_job_settings(settings: Mapping[str, object]) -> JobSettings:
    """Validate the job's slice of the app config, failing loudly if it is wrong."""
    return JobSettings.model_validate(dict(settings))


def build_output_prefix(raw_prefix: str, run_id: str) -> str:
    """`("out", "run-42")` -> `"out/run-42/"`.

    Output keys depend only on the run id, so rerunning the same run
    overwrites its own output instead of duplicating it (idempotency).
    """
    prefix = raw_prefix.strip("/")
    if prefix:
        return f"{prefix}/{run_id}/"
    return f"{run_id}/"


def split_send_results(
    payloads: Sequence[SummaryPayload],
    results: Sequence[LLMResponse | SendFailure],
) -> tuple[tuple[SummaryPayload, ...], tuple[LLMResponse, ...], tuple[SendFailure, ...]]:
    """Separate answered payloads from rejected ones, keeping answered pairs aligned.

    A single rejected payload must not abort the batch. The answered payloads
    and their responses come back as two position-aligned tuples, so they can
    be zipped together safely when parsing.
    """
    if len(payloads) != len(results):
        raise ValueError(
            f"Got {len(results)} result(s) for {len(payloads)} payload(s); "
            "the LLM client must return one result per payload"
        )

    answered_payloads: list[SummaryPayload] = []
    responses: list[LLMResponse] = []
    failures: list[SendFailure] = []
    for payload, result in zip(payloads, results, strict=True):
        if isinstance(result, SendFailure):
            failures.append(result)
        else:
            answered_payloads.append(payload)
            responses.append(result)
    return tuple(answered_payloads), tuple(responses), tuple(failures)


# ---------------------------------------------------------------------------
# Impure helpers (clock)
# ---------------------------------------------------------------------------


def get_current_timestamp() -> str:
    """Current UTC time as an ISO 8601 string."""
    return datetime.now(UTC).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# Manager (composition of I/O clients)
# ---------------------------------------------------------------------------


class CallSummaryManager:
    """Runs each step of the call summary workflow.

    The manager is composed of the concrete I/O clients from `src/io/` (a
    transcript source, an LLM client, an output store), which are passed in
    and never subclassed. It
    holds the intermediate results between steps. Every step follows the same
    shape: read the inputs from `self`, compute a new object (pure functions
    wherever possible), then assign it back to `self` in a single statement.
    """

    def __init__(
        self,
        settings: JobSettings,
        transcript_source: SnowflakeTranscriptSource,
        llm_client: LLMApiClient,
        output_store: S3OutputStore,
    ) -> None:
        self.settings = settings
        self.transcript_source = transcript_source
        self.llm_client = llm_client
        self.output_store = output_store

        self.output_prefix = build_output_prefix(settings.output_prefix, settings.run_id)
        self.transcripts: tuple[Transcript, ...] = ()
        self.payloads: tuple[SummaryPayload, ...] = ()
        self.answered_payloads: tuple[SummaryPayload, ...] = ()
        self.responses: tuple[LLMResponse, ...] = ()
        self.send_failures: tuple[SendFailure, ...] = ()
        self.summaries: tuple[CallSummary, ...] = ()

    def fetch_transcripts(self) -> None:
        """Pull this run's call transcripts."""
        transcripts = self.transcript_source.fetch_transcripts(self.settings.run_id)
        logger.info("Fetched %d transcript(s)", len(transcripts))
        self.transcripts = transcripts

    def build_payloads(self) -> None:
        """Turn each transcript into an LLM request payload."""
        payloads: list[SummaryPayload] = []
        for transcript in self.transcripts:
            payloads.append(build_summary_payload(transcript, model_name=self.settings.model_name))
        self.payloads = tuple(payloads)

    def send_payloads(self) -> None:
        """Send every payload to the LLM API and record rejections."""
        results = self.llm_client.send_payloads_concurrently(self.payloads)
        answered_payloads, responses, failures = split_send_results(self.payloads, results)

        if failures:
            logger.error(
                "%d of %d payload(s) rejected; continuing with %d answered payload(s). "
                "Output will be incomplete.",
                len(failures),
                len(self.payloads),
                len(answered_payloads),
            )

        self.answered_payloads = answered_payloads
        self.responses = responses
        self.send_failures = failures

    def parse_responses(self) -> None:
        """Parse and validate each LLM response into a `CallSummary`."""
        summaries: list[CallSummary] = []
        for payload, response in zip(self.answered_payloads, self.responses, strict=True):
            summaries.append(parse_summary(payload, response))
        self.summaries = tuple(summaries)

    def write_summaries(self) -> tuple[str, ...]:
        """Write the summaries and return the keys written."""
        key = f"{self.output_prefix}summaries.jsonl"
        written_key = self.output_store.write_summaries(key, self.summaries)
        logger.info("Wrote %d summaries to %s", len(self.summaries), written_key)
        return (written_key,)

    def write_status(self, status: JobStatus) -> None:
        """Write the run's status file."""
        self.output_store.write_status(f"{self.output_prefix}status.json", status)


# ---------------------------------------------------------------------------
# Job composition root
# ---------------------------------------------------------------------------


def build_call_summary_manager(
    settings: JobSettings, secrets: Mapping[str, str]
) -> CallSummaryManager:
    """Create the concrete I/O clients and inject them into the manager.

    This is the only place in the job that knows which concrete clients are used.
    """
    return CallSummaryManager(
        settings=settings,
        transcript_source=SnowflakeTranscriptSource(password=secrets["DB_PASSWORD"]),
        llm_client=LLMApiClient(
            api_key=secrets["API_KEY"], max_concurrency=settings.max_concurrency
        ),
        output_store=S3OutputStore(bucket=settings.bucket),
    )


# ---------------------------------------------------------------------------
# Facade
# ---------------------------------------------------------------------------


def run_call_summary_pipeline(manager: CallSummaryManager) -> None:
    """Run the steps in order and keep the status file up to date.

    This function takes a ready-made manager, so tests can build one with
    `unittest.mock.create_autospec(SnowflakeTranscriptSource)` (and likewise
    for the other clients) and never touch Snowflake, the LLM API, or S3.
    """
    started_status = JobStatus(
        state=RunState.IN_PROGRESS,
        run_id=manager.settings.run_id,
        started_at=get_current_timestamp(),
    )
    manager.write_status(started_status)

    output_keys: tuple[str, ...] = ()
    try:
        manager.fetch_transcripts()
        manager.build_payloads()
        manager.send_payloads()
        manager.parse_responses()
        output_keys = manager.write_summaries()

        # The successful output has already been written above. The job still
        # must not report success when some payloads were rejected.
        if manager.send_failures:
            raise IncompleteInferenceError(manager.send_failures, len(manager.payloads))
    except Exception as error:
        manager.write_status(
            started_status.model_copy(
                update={
                    "state": RunState.FAILED,
                    "completed_at": get_current_timestamp(),
                    "output_keys": output_keys,
                    "failed_count": len(manager.send_failures),
                    "error": str(error),
                }
            )
        )
        raise

    manager.write_status(
        started_status.model_copy(
            update={
                "state": RunState.SUCCESS,
                "completed_at": get_current_timestamp(),
                "output_keys": output_keys,
            }
        )
    )


def run_call_summary(config: AppConfig) -> None:
    """Facade for the call summary job. This is the only function `main.py` calls."""
    logger.info("Beginning call summary job...")
    settings = build_job_settings(config.settings)
    manager = build_call_summary_manager(settings, config.secrets)
    run_call_summary_pipeline(manager)
    logger.info("Call summary job completed successfully.")
