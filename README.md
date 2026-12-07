# job-feed-starter

A small Python job feed containing 325 fictional job posts.

## Requirements
- Python 3.9 or newer
- `pytest` to run the test suite

## Run tests
From this directory:

```bash
python -m pip install pytest
python -m pytest -q
```

## Run the backend API
From this directory:

```bash
python -m jobfeed.server
```

The server listens on `http://127.0.0.1:8000`.

Example requests:

```text
GET http://127.0.0.1:8000/jobs
GET http://127.0.0.1:8000/jobs?city=Pune&q=analyst
GET http://127.0.0.1:8000/jobs?city=Bangalore&fresher_only=false
```

The response is JSON with a `count` and a `jobs` array. Results are sorted newest-first.
The `q` parameter searches within job titles. `fresher_only` defaults to `true`.

## Python search function

```python
from jobfeed.feed import load, search

jobs = load("data/jobs.json")
results = search(jobs, city="Pune", role_contains="analyst")
```

All job records in `data/jobs.json` are fictional practice data.
