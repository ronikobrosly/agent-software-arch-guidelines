# Batch inference app structure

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
│   ├── main.py                      # composition root / thin dispatcher
│   ├── config.py                    # AppConfig + Environment, importable by jobs
│   ├── io/
│   │   ├── __init__.py
│   │   ├── query_snowflake.py       # pull the population to score
│   │   ├── get_s3_config.py
│   │   ├── load_s3_model.py         # pickled model (or LLM client setup)
│   │   ├── call_llm_api.py          # e.g. Anthropic calls, with batching/retries
│   │   └── write_predictions.py     # write scores back to warehouse / S3
│   └── job_xxx/
│       ├── __init__.py
│       ├── job_xxx.py               # facade: load -> features -> predict -> postprocess
│       ├── models.py                # pydantic data models (not AI/ML models)
│       ├── etl/
│       │   ├── __init__.py
│       │   └── build_features.py    # pure feature transformations
│       ├── inference/
│       │   ├── __init__.py
│       │   ├── predict.py           # pure: model + features -> raw predictions
│       │   ├── prompts.py           # prompt templates (LLM jobs)
│       │   └── postprocess.py       # thresholds, parsing LLM output, validation
│       └── utils/
│           ├── __init__.py
│           ├── io_utils.py
│           └── aws_utils.py
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── conftest.py
│   │   ├── test_build_features.py
│   │   ├── test_predict.py
│   │   ├── test_postprocess.py
│   │   ├── test_io_utils.py
│   │   ├── test_aws_utils.py
│   │   ├── test_query_snowflake.py
│   │   ├── test_load_s3_model.py
│   │   └── test_main.py
│   └── integration/
│       ├── data/
│       │   ├── mock_snowflake_data.csv
│       │   ├── mock_llm_responses.json
│       │   └── tiny_model.pkl
│       ├── conftest.py
│       ├── test_happy_path.py
│       ├── test_idempotent_rerun.py
│       ├── test_bad_config.py
│       └── test_bad_model_output.py
├── docs/
│   ├── a.md
│   ├── b.pdf
│   └── c.txt
└── scripts/
    ├── experiment1.py
    └── inspect_predictions.sh
```
