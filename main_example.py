"""Example `src/main.py` for a pure ETL project: composition root and thin dispatcher.

This file is a reference for how `main.py` should look in a project that follows
`AGENTS.md` and was declared a non-inference, pure ETL job (see
`etl_job_structure.md`). A project holds one kind of job; `JobType` enumerates
the individual ETL jobs it can run. For a trainer, batch inference, or
real-time API project, keep the same skeleton and change the enum members and
the job facades being dispatched.

It does only the following, in order:

1. Reads environment variables (job type, environment, config path)
2. Configures logging (level, environment, UTC `%H:%M:%S` timestamp)
3. Fetches secrets
4. Reads the config file into a validated config object
5. Dispatches to exactly one job facade

No business logic lives here. Each job's facade (`src/<job_name>/<job_name>.py`) owns
its own extract -> transform -> load flow. `main.py` only
wires dependencies together and hands them over (composition root pattern).

The job imports below are placeholders, so this file is illustrative and will
not run until they point at real modules.
"""

import logging
import os
import sys
import time
import tomllib
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path
from types import MappingProxyType

from pydantic import BaseModel, ConfigDict

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class JobType(StrEnum):
    """ETL jobs this codebase can run. Chosen via the `JOB_TYPE` env var."""

    CUSTOMER_JOURNEY = "customer_journey"  # nightly fetch/transform/write to a database
    FEATURE_DRIFT_CHECK = (
        "feature_drift_check"  # triggered drift math on a deployed model
    )
    PARTS_SUPPLY_SIMULATION = (
        "parts_supply_simulation"  # finite-state machine simulation
    )


class Environment(StrEnum):
    """Deployment environments. Delete this enum (and its uses) if the project
    has no notion of QA/Testing/Staging/Prod."""

    QA = "qa"
    TESTING = "testing"
    STAGING = "staging"
    PROD = "prod"


# ---------------------------------------------------------------------------
# Config object
# ---------------------------------------------------------------------------


class AppConfig(BaseModel):
    """Validated, immutable config handed to the job facade.

    Fields shared by every job live here. Job-specific settings go in the
    `settings` mapping (or in a job-specific pydantic model that the job
    facade builds from it).
    """

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    job_type: JobType
    environment: Environment
    log_level: str = "INFO"
    settings: Mapping[str, object]
    secrets: Mapping[str, str]


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------


class EnvironmentFilter(logging.Filter):
    """Stamps every log record with the environment type."""

    def __init__(self, environment: Environment) -> None:
        super().__init__()
        self._environment = environment

    def filter(self, record: logging.LogRecord) -> bool:
        record.environment = self._environment.value
        return True


def configure_logging(environment: Environment, log_level: str) -> logging.Logger:
    """Set up the root logger: `LEVEL | environment | HH:MM:SS (UTC) | message`."""
    formatter = logging.Formatter(
        fmt="%(levelname)s | %(environment)s | %(asctime)s | %(message)s",
        datefmt="%H:%M:%S",
    )
    formatter.converter = time.gmtime  # UTC rather than local time

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    handler.addFilter(EnvironmentFilter(environment))

    root = logging.getLogger()
    root.handlers.clear()  # idempotent: calling twice doesn't duplicate output
    root.addHandler(handler)
    root.setLevel(log_level.upper())
    return logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pure helpers (deterministic, no I/O)
# ---------------------------------------------------------------------------


def parse_job_type(raw_value: str | None) -> JobType:
    """Turn the raw `JOB_TYPE` env var into a `JobType`, or fail loudly."""
    valid_values = ", ".join(job_type.value for job_type in JobType)
    if raw_value is None:
        raise ValueError(f"JOB_TYPE is not set. Expected one of: {valid_values}")
    try:
        return JobType(raw_value.strip().lower())
    except ValueError:
        raise ValueError(
            f"Unknown JOB_TYPE {raw_value!r}. Expected one of: {valid_values}"
        ) from None


def parse_environment(raw_value: str | None) -> Environment:
    """Turn the raw `APP_ENV` env var into an `Environment`, or fail loudly."""
    valid_values = ", ".join(environment.value for environment in Environment)
    if raw_value is None:
        raise ValueError(f"APP_ENV is not set. Expected one of: {valid_values}")
    try:
        return Environment(raw_value.strip().lower())
    except ValueError:
        raise ValueError(
            f"Unknown APP_ENV {raw_value!r}. Expected one of: {valid_values}"
        ) from None


def build_config_path(config_dir: Path, environment: Environment) -> Path:
    """Config files are per-environment: `config/prod.toml`, `config/qa.toml`, ..."""
    return config_dir / f"{environment.value}.toml"


def build_config(
    job_type: JobType,
    environment: Environment,
    raw_config: Mapping[str, object],
    secrets: Mapping[str, str],
) -> AppConfig:
    """Combine parsed file contents, secrets, and env choices into one config."""
    log_level = str(raw_config.get("log_level", "INFO"))
    settings = raw_config.get("settings", {})
    if not isinstance(settings, dict):
        raise TypeError("`settings` in the config file must be a table/mapping")
    return AppConfig(
        job_type=job_type,
        environment=environment,
        log_level=log_level,
        settings=MappingProxyType(settings),
        secrets=MappingProxyType(dict(secrets)),
    )


# ---------------------------------------------------------------------------
# I/O (kept at the edges: env vars, secret stores, files)
# ---------------------------------------------------------------------------


def fetch_env_var(name: str) -> str | None:
    """Read one environment variable."""
    return os.environ.get(name)


def fetch_secrets(
    environment: Environment, secret_names: tuple[str, ...]
) -> Mapping[str, str]:
    """Fetch secrets for this environment.

    Replace the body with your real secret store (AWS Secrets Manager, GCP
    Secret Manager, Vault, ...), using `environment` to pick the right path.
    Here we simply read them from environment variables.
    """
    secrets: dict[str, str] = {}
    for name in secret_names:
        value = os.environ.get(name)
        if value is None:
            raise RuntimeError(f"Missing required secret: {name}")
        secrets[name] = value
    return MappingProxyType(secrets)


def read_config_file(config_path: Path) -> Mapping[str, object]:
    """Read a TOML config file from disk."""
    with config_path.open("rb") as config_file:
        return MappingProxyType(tomllib.load(config_file))


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------


def run_job(config: AppConfig, logger: logging.Logger) -> None:
    """Thin dispatcher: pick one ETL job facade and hand it the config.

    Job modules are imported lazily so a run only loads the code (and
    dependencies) of the job it actually executes.
    """
    logger.info("Starting %s job", config.job_type.value)

    match config.job_type:
        case JobType.CUSTOMER_JOURNEY:
            from src.customer_journey.customer_journey import run_customer_journey

            run_customer_journey(config)
        case JobType.FEATURE_DRIFT_CHECK:
            from src.feature_drift_check.feature_drift_check import (
                run_feature_drift_check,
            )

            run_feature_drift_check(config)
        case JobType.PARTS_SUPPLY_SIMULATION:
            from src.parts_supply_simulation.parts_supply_simulation import (
                run_parts_supply_simulation,
            )

            run_parts_supply_simulation(config)

    logger.info("Finished %s job", config.job_type.value)


# ---------------------------------------------------------------------------
# Composition root
# ---------------------------------------------------------------------------

REQUIRED_SECRETS: tuple[str, ...] = ("DB_PASSWORD", "API_KEY")
DEFAULT_CONFIG_DIR = Path("config")


def main() -> None:
    """Wire everything together, then dispatch."""
    # 1. Environment variables: what to run, and where
    job_type = parse_job_type(fetch_env_var("JOB_TYPE"))
    environment = parse_environment(fetch_env_var("APP_ENV"))
    config_dir = Path(fetch_env_var("CONFIG_DIR") or DEFAULT_CONFIG_DIR)

    # 2. Config file -> raw values (read first so the log level is known)
    raw_config = read_config_file(build_config_path(config_dir, environment))

    # 3. Logging (needs environment + log level)
    logger = configure_logging(environment, str(raw_config.get("log_level", "INFO")))

    # 4. Secrets
    secrets = fetch_secrets(environment, REQUIRED_SECRETS)

    # 5. Config object
    config = build_config(job_type, environment, raw_config, secrets)

    # 6. Dispatch
    try:
        run_job(config, logger)
    except Exception:
        logger.exception("Job %s failed", job_type.value)
        raise


if __name__ == "__main__":
    main()
