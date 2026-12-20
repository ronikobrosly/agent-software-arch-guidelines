# https://tree.nathanfriend.com/?s=(%27optizs!(%27fancyT~fullPath!false~trailingSlashT~rootDotT)~V(%27V%27pyproject.toml2uv.lQ2README.md2CLAUDE.md2.gitXDQerfile2.dQerXMakefile2srcG6GYo*6*F54*N4*O4GW*Z4__*W4*etlK6K5_B4K74*JK6KJs4%20%23%20B%20Js%20%7Bnot%20AI%2FML%20Js%7D*8K6Kio_84Kaws_842HsG9H4Gunit*9H0process_5_B0math0xgboost0io_80aws_80F50N0O0Yntegratiz*BKmQ_5_B.csvKmQ_7_B.jsz*9H0happy_path0bad_9ig0bad_Fresults42docsGa.mdGb.pdfGc.txt2scriptsGexperiment14Grun_Fexplore_output.sh%27)~versiz!%271%27)*G--%20%2004*H_2%5Cn4.py5snowflake6Z__47googlemaps8utils9czfBdataFquery_G2-HtestJmodelK*-Nget_s3_9igO7_api_callQockT!trueVsource!Wjob_xxxXignore2Ymain4GiZ__initzon%01zZYXWVTQONKJHGFB98765420-*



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
│   ├── main.py
│   ├── io/
│   │   ├── __init__.py
│   │   ├── query_snowflake.py
│   │   ├── get_s3_config.py
│   │   └── googlemaps_api_call.py
│   └── job_xxx/
│       ├── __init.py__
│       ├── job_xxx.py
│       ├── etl/
│       │   ├── __init__.py
│       │   ├── snowflake_data.py
│       │   └── googlemaps.py
│       ├── model/
│       │   ├── __init__.py
│       │   └── models.py # data models (not AI/ML models)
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