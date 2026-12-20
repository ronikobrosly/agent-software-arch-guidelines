"""Example `src/config.py`: the config object shared by `main.py` and every job.

`AppConfig` lives in its own module rather than in `main.py` so that job
modules can import it at runtime. Importing it from `main.py` would be
circular (`main.py` imports the job modules), and running `python -m src.main`
would load `main.py` a second time under a different module name.

This module only defines types. Building the config (reading env vars, files,
and secrets) happens in `main.py`; see `main_example.py`.
"""

from collections.abc import Mapping
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class Environment(StrEnum):
    """Deployment environments. Delete this enum (and its uses) if the project
    has no notion of QA/Testing/Staging/Prod."""

    QA = "qa"
    TESTING = "testing"
    STAGING = "staging"
    PROD = "prod"


class AppConfig(BaseModel):
    """Validated, immutable config handed to the job facade.

    Fields shared by every job live here. Job-specific settings go in the
    `settings` mapping, and each job facade validates them into its own frozen
    pydantic model (see `JobSettings` in `job_module_example.py`).
    """

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    environment: Environment
    log_level: str = "INFO"
    settings: Mapping[str, object]
    secrets: Mapping[str, str]
