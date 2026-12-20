# Software architecture guidelines for agents

## Overview

The purpose of this repo is to codify my preferences for python-based, data science or AI/ML engineering software. For is overkill for any effort that can be accomplished for < 500 lines of code; this is only meant for python projects that involve more than a single, small script. It is influenced by the following software patterns:

- Compositionality (instead of inheritance)
    - Compositional root pattern
- "Functional" design
    - we try to keep functions pure
    - keep domain rules and transformations pure and deterministic
    - keep I/O and network calls separate
    - idempotency
    - but no recursive functions, sum, filter, reduce, etc. type functions
    - dictionaries should be immutable (with either `frozendict` in python 3.15+ or `types.MappingProxyType` if earlier version of python. Otherwise, don't care about immutability.)
- A thin "dispatcher" or "front controller" pattern
- "Facade" pattern

## Questions to answer before building code

There are a few architectural decision points that must be made at the start. The decisions that are made will determine the structure of the code. YOU MUST ASK THE USER ABOUT THESE DECISIONS BEFORE BUILDING OUT CODE:

1) Is this application meant to be a:
    - non-inference, pure ETL job 
    - a "trainer" job that trains or finetunes classic ML or a more recent AI model
    - batch inference job (either classic ML or modern AI)
    - real time API inference job (again, either classic ML or modern AI)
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

Stick with `uv`, a `pyproject.toml` file, and a `uv.lock` file for versioning python, creating a virtual environment, and installing dependencies. The `pyproject.toml` should come built-in with Astral packages `pytest`, `ruff`, `ty`, `pydantic`, `ipython`.

The Dockerfile should use a Ubuntu 26 LTS / Python base image. It should install `uv`

The `Makefile` should have the following commands:

- `build`: builds the docker container
- `pyshell`: build the container and run an ipython shell inside it
- `test`: run build image and run tests in the container
- `run`: build and run trainer in the local enviornment
- `stop`: stop the application and container
- `get-logs`: get logs from the running container


## Testing


## Types of app templates, and their file and folder structure

### Pure ETL job (just standard software)

This is a scheduled or triggered job that does not train a AI/ML model or do inference. Examples include:

* A nightly job to fetch and transform customer journey data and write to a database
* A triggered job that does some basic math to check for model feature drift in an already deployed model
* A simple finite-state machine job simulates future quantities of car shop part supplies

See `etl_job_structure.md` for an example file and folder tree.

### Trainer job

This is a scheduled or triggered job that trains or finetunes a AI/ML model. Examples include:

* Queries the latest time series data from InfluxDB and trains a GAM for time series forecasting
* Fetches the latest finetuning data from S3 and finetunes the open weight `laya` AI model

See `trainer_job_structure.md` for an example file and folder tree.

### Batch inference job

This is a scheduled or triggered job that performs inference on a set of observations. It may potentially require a pickled model. It is not a real time. Examples include:

* Using a pickled classification model to predict churn risk among an entire population of users.
* Making a series of frontier AI model calls to Anthropic's Sonnet LLM to create many summaries from the transcripts of many customer phone calls. 

See `batch_inference_job_structure.md` for an example file and folder tree.

### Real time API inference job

This is a real time API that performs inference. It may potentially require a pickled model. Examples include:

* A `fastapi` API that performs inference using an already-trained XGBoost model
* An API that makes a call to DeepSeek V4 Pro, does some transformations and checks on the output 

See `realtime_inference_job_structure.md` for an example file and folder tree.


## `main.py` entrypoint

The `main.py` entrypoint should do the following:

* Specify a `JobType` enum that enumerates job types
* `JobType` is specified from environmental variables
* Secrets are fetched
* Environmental variables are fetched
* If QA/Testing/Staging/Prod environments are involved, they are determined here
* Config files are read and a config object is created 
* There is an if/else or switch statement that runs one of the job types

See an example in `main_example.py`

## Misc

* All methods should begin with a verb (e.g. `pull_s3_data`, `fetch_config`, etc.)
* Type hints should be used throughout
* The built-in logging library should be used and logs should be formatted with:
    - kind of log (e.g. INFO, DEBUG, WARNING, etc.)
    - environment type
    - UTC timestamp with time as '%H:%M:%S'