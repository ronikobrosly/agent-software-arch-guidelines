# ETL app structure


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
│   ├── main.py                               # composition root / thin dispatcher
│   ├── config.py                             # AppConfig + Environment, importable by jobs
│   ├── io/
│   │   ├── __init__.py
│   │   ├── query_snowflake.py                # extract: raw source data
│   │   ├── get_s3_config.py
│   │   └── googlemaps_api_call.py            # extract: enrichment data
│   └── job_xxx/
│       ├── __init__.py
│       ├── job_xxx.py                        # facade: extract -> transform -> load
│       ├── models.py                         # pydantic data models (not AI/ML models)
│       ├── etl/
│       │   ├── __init__.py
│       │   ├── snowflake_data.py             # pure transformations
│       │   └── googlemaps.py                 # pure transformations
│       └── utils/
│           ├── __init__.py
│           ├── io_utils.py
│           └── aws_utils.py
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── conftest.py
│   │   ├── test_process_snowflake_data.py
│   │   ├── test_io_utils.py
│   │   ├── test_aws_utils.py
│   │   ├── test_query_snowflake.py
│   │   ├── test_get_s3_config.py
│   │   ├── test_googlemaps_api_call.py
│   │   └── test_main.py
│   └── integration/
│       ├── data/
│       │   ├── mock_snowflake_data.csv
│       │   └── mock_googlemaps_data.json
│       ├── conftest.py
│       ├── test_happy_path.py
│       ├── test_bad_config.py
│       └── test_bad_query_results.py
├── docs/
│   ├── a.md
│   ├── b.pdf
│   └── c.txt
└── scripts/
    ├── experiment1.py
    └── run_query_explore_output.sh
```