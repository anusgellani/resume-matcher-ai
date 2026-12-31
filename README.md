# resume-matcher-ai

Reproducible synthetic data for a resume to job matcher. Runs on a laptop CPU, no paid API keys.
Requires Python 3.12 or newer.

## Setup (3 steps)

1. Create and activate a virtual environment
   - Windows PowerShell: `py -m venv .venv` then `.\.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
2. Install: `python -m pip install -r requirements.txt`
3. Generate and test: `python -m matcher.data_gen` then `pytest -q`

## Sample output

```
candidates: 300
jobs: 60
outcomes: 1200
```

## Design notes

- One `random.Random(seed)` instance; no global random state and no current time.
- Timestamps fall between 1 January and 30 June 2026 (UTC).
- Skills include aliases, mixed casing and trailing spaces; some fresh graduates have sparse profiles.
- All data is synthetic. `shortlisted` depends on required-skill overlap plus noise.
