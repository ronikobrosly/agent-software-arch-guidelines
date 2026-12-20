# Software architecture guidelines for agents

## Overview

The purpose of this repo is to codify my preferences for python-based, data science or AI/ML engineering software. For is overkill for any effort that can be accomplished for < 400 lines of code; this is only meant for python projects that involve more than a single, small script. It is influenced by the following software patterns:

- Compositionality (instead of inheritance)
    - Compositional root
- "Functional" design
    - we try to keep functions pure
    - keep domain rules and transformations pure and deterministic
    - keep I/O and network calls separate
    - idempotency
    - but no recursive functions, sum, filter, etc type functions
- A thin "dispatcher" or "front controller" pattern
- "Facade" pattern

## Questions to answer before building code

There are a few architectural decision points that must be made at the start. YOU MUST ASK THE USER ABOUT THESE DECISIONS BEFORE BUILDING OUT CODE:

1) Is this application meant to be a:
    - non-inference, pure ETL job 
    - a "trainer" job that trains or finetunes classic ML or a more recent AI model
    - batch inference job (either classic ML or modern AI)
    - real time API inference job (again, either classic ML or modern AI)
2) Is this meant to be a short-term, quick project or full-on deployed software that requires rigor?
    - short-term/quick project: skip the `Dockerfile`, `.dockerignore`, `Makefile`, and tests. Simple `uv` will suffice.
    - will be deployed and needs rigor: use Docker, `Makefile`, and full test suite. 

## Dependencies, virtual environments, setup, project-level supporting files

Stick with `uv`, a `pyproject.toml` file, and a `uv.lock` file for versioning python, creating a virtual environment, and installing dependencies. The `pyproject.toml` should come built-in with Astral packages `pytest`, `ruff`, `ty`, and `ipython`.

The Dockerfile should use a Ubuntu 26 LTS / Python base image. It should install `uv`

The `Makefile` should have the following commands:

- `build`: builds the docker container
- `pyshell`: build the container and run an ipython shell inside it
- `test`: run build image and run tests in the container
- `run`: build and run trainer in the local enviornment
- `stop`: stop the application and container
- `get-logs`: stream logs from the running container


## Testing


## File and folder structure

The file and folder structure depends on the purpose of the app

### Pure ETL job (just standard software)

### Trainer job

### Batch inference job

### Real time API inference job





