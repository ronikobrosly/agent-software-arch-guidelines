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
- "Facade" patterns

## Dependencies, virtual environments, and setup

Stick with `uv`, a `pyproject.toml` file, and a `uv.lock` file for versioning python, creating a virtual environment, and installing dependencies.   

IMPORTANT: Always ask the user if they want to use a `Dockerfile`, `.dockerignore`, and `Makefile`. This is because if this effort is a short-term, medium-complexity project, then those three files probably aren't needed, and `uv` and virtual environments will suffice. However, if this project is meant to be actually deployed and needs rigor, they are indispensable. 


## Testing


## File and folder structure