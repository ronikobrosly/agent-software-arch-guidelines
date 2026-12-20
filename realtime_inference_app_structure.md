# Real time API inference app structure

```
.
├── pyproject.toml
├── uv.lock
├── README.md
├── CLAUDE.md
├── .gitignore
├── Dockerfile
├── .dockerignore
├── Makefile
├── src/
│   ├── __init__.py
│   ├── main.py                      # composition root: builds the FastAPI app, loads model once at startup
│   ├── config.py                    # AppConfig + Environment, importable by jobs
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py                # thin handlers: /predict, /health, /ready
│   │   ├── schemas.py               # pydantic request/response models
│   │   ├── dependencies.py          # injects the loaded model / clients
│   │   └── errors.py                # exception handlers, error responses
│   ├── io/
│   │   ├── __init__.py
│   │   ├── get_s3_config.py
│   │   ├── load_s3_model.py         # pickled model, loaded once at startup
│   │   └── call_llm_api.py          # e.g. DeepSeek / Anthropic calls, with timeouts/retries
│   └── job_xxx/
│       ├── __init__.py
│       ├── job_xxx.py               # facade: validate -> features -> predict -> postprocess
│       ├── models.py                # pydantic data models (not AI/ML models)
│       ├── inference/
│       │   ├── __init__.py
│       │   ├── build_features.py    # pure, per-request feature transformations
│       │   ├── predict.py           # pure: model + features -> prediction
│       │   ├── prompts.py           # prompt templates (LLM APIs)
│       │   └── postprocess.py       # output checks, guardrails, formatting
│       └── utils/
│           ├── __init__.py
│           └── logging_utils.py     # request IDs, latency logging
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── conftest.py
│   │   ├── test_build_features.py
│   │   ├── test_predict.py
│   │   ├── test_postprocess.py
│   │   ├── test_schemas.py
│   │   ├── test_load_s3_model.py
│   │   └── test_main.py
│   └── integration/
│       ├── data/
│       │   ├── sample_requests.json
│       │   ├── mock_llm_responses.json
│       │   └── tiny_model.pkl
│       ├── conftest.py              # FastAPI TestClient fixture
│       ├── test_predict_endpoint.py
│       ├── test_health_endpoints.py
│       ├── test_invalid_request.py
│       └── test_upstream_failure.py
├── docs/
│   ├── a.md
│   ├── b.pdf
│   └── c.txt
└── scripts/
    ├── experiment1.py
    ├── send_sample_request.sh
    └── load_test.py
```
