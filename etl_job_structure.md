# https://tree.nathanfriend.com/?s=(%27options!(%27fancyN~fullPQh!false~trailingSlashN~rootDotN)~T(%27T%27pyproject.toml6uv.lock6README.md6CLAUDE.md6.gitWDockzfile6.dockzWMakefile6src-B-Yo*B*H7XKX85-job1*Z5__*etl*4JXmodel*4mQhX4VX9*4B*4io_9X4aws_956Gs-FG5-unit*FG0J0mQh0V0io_90aws_90H70K080YntegrQion*FG0happy_pQhIFigO1O2IH_results56docs-a.md-b.pdf-c.txt6scripts-expziment15-run_H_explore_output.sh%27)~vzsion!%271%27)*-4-640XG_4%20%205.py6%5Cn7_snowflake8googlemaps_api_call9utilsBZ__5FconfGtestHquzyI0bad_Jprocess7_dQaKget_s3_FigN!trueOIfeQuresQatTsource!VxgboostWignore6X5*Ymain5-iZ__initzer%01zZYXWVTQONKJIHGFB9876540-*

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
│   ├── main.py
│   ├── io/
│   │   ├── __init__.py
│   │   ├── query_snowflake.py
│   │   ├── get_s3_config.py
│   │   └── googlemaps_api_call.py
│   └── job1/
│       ├── __init.py__
│       ├── etl/
│       │   └── process_snowflake_data.py
│       ├── model/
│       │   ├── math.py
│       │   └── xgboost.py
│       └── utils/
│           ├── __init__.py
│           ├── io_utils.py
│           └── aws_utils.py
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   ├── conftest.py
│   │   ├── test_process_snowflake_data.py
│   │   ├── test_math.py
│   │   ├── test_xgboost.py
│   │   ├── test_io_utils.py
│   │   ├── test_aws_utils.py
│   │   ├── test_query_snowflake.py
│   │   ├── test_get_s3_config.py
│   │   ├── test_googlemaps_api_call.py
│   │   └── test_main.py
│   └── integration/
│       ├── conftest.py
│       ├── test_happy_path.py
│       ├── test_bad_config.py
│       ├── test_bad_features1.py
│       ├── test_bad_features2.py
│       └── test_bad_query_results.py
├── docs/
│   ├── a.md
│   ├── b.pdf
│   └── c.txt
└── scripts/
    ├── experiment1.py
    └── run_query_explore_output.sh