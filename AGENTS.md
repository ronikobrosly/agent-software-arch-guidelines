# Software architecture guidelines for agents

## Overview

The purpose of this repo is to codify my preferences for python-based, data science or AI/ML engineering software. This is overkill for any effort that can be accomplished in < 500 lines of code; this is only meant for python projects that involve more than a single, small script. It is influenced by the following software patterns:

- Compositionality (instead of inheritance)
    - Compositional root pattern
- "Functional" design
    - we try to keep functions pure
    - keep domain rules and transformations pure and deterministic
    - keep I/O and network calls separate
    - idempotency
    - instead of modifying class attributes in place, generally save them as new standalone objects, modify them, and then eventually write it back to the class object
    - but no recursive functions, `map`, `filter`, `reduce`, etc. type functions: use plain `for` loops or comprehensions instead
    - dictionaries should be immutable (with either `frozendict` in python 3.15+ or `types.MappingProxyType` if earlier version of python. Otherwise, don't care about immutability.)
    - prefer frozen pydantic models (`model_config = ConfigDict(frozen=True)`) over plain dictionaries for structured data (configs, payloads, statuses, records). Reserve dictionaries for genuinely key-value data with arbitrary keys
    - define pydantic data models in a standalone models module, never inline in facades, pipelines, or helpers. Each job keeps its models in `src/<job_name>/models.py`, next to the job facade ("models" means data models, not AI/ML models; AI/ML model code goes in the job's `model/` package, never in `models.py`). That module contains only pydantic models and the enums their fields use: no I/O and no business logic. Two exceptions: `AppConfig` lives in `src/config.py`, and a real time API's request/response schemas live in `src/api/schemas.py`. See `models_example.py`
- A thin "dispatcher" or "front controller" pattern
- "Facade" pattern

## Questions to answer before building code

There are a few architectural decision points that must be made at the start. The decisions that are made will determine the structure of the code. YOU MUST ASK THE USER ABOUT THESE DECISIONS BEFORE BUILDING OUT CODE:

1) Is this application meant to be a:
    - non-inference, pure ETL app
    - a "trainer" app that trains or finetunes classic ML or a more recent AI model
    - batch inference app (either classic ML or modern AI)
    - real time API inference app (again, either classic ML or modern AI)
2) Is this meant to be a short-term, quick project or full-on deployed software that requires rigor?
    - short-term/quick project: skip the `Dockerfile`, `.dockerignore`, `Makefile`, and tests. Simple `uv` will suffice.
    - will be deployed and needs rigor: use Docker, `Makefile`, and full test suite. 
3) Should there be a notion of QA/Testing/Staging/Prod environments?
    - No
    - Yes 
4) Should any of the following extra utilities or software be included?
    - `alembic` for maintaining a record of migrations
    - databases-specific software (e.g. should the agent expect that Postgres will be used?) 
    - `sqlalchemy` in case the user wants to avoid writing raw SQL and use an ORM
    - other

## Dependencies, virtual environments, setup, project-level supporting files

Stick with `uv`, a `pyproject.toml` file, and a `uv.lock` file for versioning python, creating a virtual environment, and installing dependencies. The `pyproject.toml` should come built-in with the packages `pytest`, `ruff`, `ty`, `pydantic`, `ipython`.

The Dockerfile should be a multi-stage build on Ubuntu 26.04 LTS:

- **Build stage (`FROM ubuntu:26.04 AS builder`):** Copy in `uv` (`COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/`), install Python with `uv`, and run `uv sync --frozen` to build the virtual environment.
- **Runtime stage:** Canonical's chiselled Python image, `ubuntu/python:<python version>-26.04_stable`. It holds only the Python runtime: no shell, no package manager, no `uv`. Copy the virtual environment and `src/` into it from the build stage. The Python version must match the one `uv` installed in the build stage. If there is no `26.04` tag for the Python version you need, use `ubuntu:26.04` for the runtime stage too.
- Because the runtime image has no shell, the `pyshell` and `test` Makefile targets should build and run the build stage (`docker build --target builder`) with dev dependencies installed.

The `Makefile` should have the following commands:

- `build`: builds the docker container
- `pyshell`: build the container and run an ipython shell inside it
- `test`: run build image and run tests in the container
- `run`: build and run the app in the local environment
- `stop`: stop the application and container
- `get-logs`: get logs from the running container


## Testing

The tests should not extend beyond the boundary of the application. Calls to be AWS/GCP/Azure, API calls to external services, calls to databases, etc should all be mocked. The mock data to various external sources should be saved in the `tests/` folder in a folder named `data/`. They should be saved as CSVs or JSON or other simple flatfiles.  

## Types of app templates, and their file and folder structure

### Pure ETL app (just standard software)

This is a scheduled or triggered app that does not train a AI/ML model or do inference. Examples include:

* A nightly app to fetch and transform customer journey data and write to a database
* A triggered app that does some basic math to check for model feature drift in an already deployed model
* A simple finite-state machine app simulates future quantities of car shop part supplies

See `etl_app_structure.md` for an example file and folder tree.

### Trainer app

This is a scheduled or triggered app that trains or finetunes a AI/ML model. Examples include:

* Queries the latest time series data from InfluxDB and trains a GAM for time series forecasting
* Fetches the latest finetuning data from S3 and finetunes the open weight `laya` AI model

See `trainer_app_structure.md` for an example file and folder tree.

### Batch inference app

This is a scheduled or triggered app that performs inference on a set of observations. It may potentially require a pickled model. It is not a real time. Examples include:

* Using a pickled classification model to predict churn risk among an entire population of users.
* Making a series of frontier AI model calls to Anthropic's Sonnet LLM to create many summaries from the transcripts of many customer phone calls. 

See `batch_inference_app_structure.md` for an example file and folder tree.

### Real time API inference app

This is a real time API that performs inference. It may potentially require a pickled model. Examples include:

* A `fastapi` API that performs inference using an already-trained XGBoost model
* An API that makes a call to DeepSeek V4 Pro, does some transformations and checks on the output 

See `realtime_inference_app_structure.md` for an example file and folder tree.


## `main.py` entrypoint

The `main.py` entrypoint should do the following:

* Specify a `JobType` enum that enumerates job types
* `JobType` is specified from environmental variables
* Secrets are fetched
* Environmental variables are fetched
* If QA/Testing/Staging/Prod environments are involved, they are determined here
* Config files are read and a config object is created. The `AppConfig` class itself (plus the `Environment` enum it uses) lives in `src/config.py`, not in `main.py`, so job modules can import it without a circular import. See `config_example.py`
* There is an if/else or switch statement that runs one of the job types

See an example in `main_example.py`

## The notion of jobs

Within each of the four types of apps mentioned previously (ETL app, trainer app, batch inference app, and real time API app), there can be one or more "jobs". For example, a real time API might be a wrapper around a frontier LLM. Perhaps the API app allows users to both request a summary of a long technical doc and also to answer questions about a cloud service using RAG. In that example, the summary endpoint and pipeline would be a "summary" job and the cloud service would be a separate "cloud_service_RAG" job. This is because they involve different prompts, pipelines, guardrails, etc. These jobs are shown in the app structure markdown files as `job_xxx`.

Each job is a package `src/<job_name>/` whose parent module `src/<job_name>/<job_name>.py` is the job's facade. That module exposes exactly one public entry point, `run_<job_name>(config: AppConfig) -> None`, and it is the only thing `main.py` calls for that job (one `case` per `JobType` member in the dispatcher).

See an excerpt from an example of one of the parent job modules in `job_module_example.py` 

## Misc

* All functions and methods should begin with a verb (e.g. `pull_s3_data`, `fetch_config`, etc.)
* Type hints should be used throughout
* The built-in logging library should be used and logs should be formatted with:
    - kind of log (e.g. INFO, DEBUG, WARNING, etc.)
    - environment type
    - UTC timestamp with time as '%H:%M:%S'
* Don't repeat yourself (DRY) is good, but don't over-index on it and make everything too abstract. 