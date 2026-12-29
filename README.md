# TRACE AI: Evidence-First Root Cause Investigator for Data Pipelines

TRACE AI is a read-only agent that investigates data pipeline incidents. It checks whether an alert is real, finds the root cause with cited evidence, proposes a fix and waits for a human decision. It never applies the fix.

> **All data is simulated.** The incidents, logs, commits, credentials and dependency graphs were made for this prototype.

## How it works

```text
alert -> real incident? --no--> false alarm report (no model calls)
           | yes
           v
collect logs, metrics, changes, commits, upstream services -> mask secrets
           v
investigate (competing hypotheses) -> verify evidence, time order, support
           v
weak proof? --yes--> inconclusive (no fix proposed)
           | no
           v
fix, risks, impact, validation, rollback -> approval package

> **Note:** Timestamps without a timezone in `signal.json` or evidence files are treated as UTC.
           v
human: approve / reject / send back -> stop (nothing is executed)
```

## Setup

Needs Python 3.12+ and a Groq and/or Gemini API key.

```bash
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
```

In `.env` set:

```text
LLM_PROVIDER=groq
GROQ_API_KEY=your_key
GROQ_MODEL=openai/gpt-oss-120b
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-3.5-flash-lite
MAX_LLM_CALLS=10
```

## Run

```bash
python -m trace_ai.cli incidents/case_01 --out outputs/case_01
python -m streamlit run ui/app.py
```

| Case | Expected result |
|---|---|
| `case_01` | Schema change, diagnosed |
| `case_02` | Config change causing API rate limiting, diagnosed |
| `case_03` | False alarm |
| `case_04` | Logs missing, inconclusive |

Each run writes `report.json`, `report.md` and `trace.json`. A diagnosed case also gets `package.json`, `package.md` and `package.sha256`.

### Human decision

```bash
python -m trace_ai.approval --out outputs/case_01 --choice approve --reviewer NAME --comment "Reviewed"
```

The choices are `approve`, `reject` and `return`. The last two need a comment. One decision is allowed per package. To re-investigate after `return`, run the case again with `--note "your comment"` into a new output folder.

### Simulated live feed

```bash
python -m simulator.replay incidents/case_01 --live live/demo_01 --delay 1
```

Then select `live/demo_01` on the screen.

## Docker

With `.env` in place and Docker running:

```bash
docker compose run --build --rm trace-ai      # investigates case_01
docker compose up --build ui                  # screen at http://localhost:8501
```

## Tests and evaluation

```bash
python -m pytest -q                  # offline, uses a fake model
python -m eval.run_many --pause 60   # 42 generated cases, uses real models
```

Measured on 42 generated cases (seeds 2000, 2100, 2200):

| Measure | Correct |
|---|---|
| Incident or false alarm | 42 of 42 |
| Status | 40 of 42 |
| Failure domain | 39 of 42 |
| Root cause (keyword check, lenient) | 41 of 42 |
| Wrong with high confidence | 0 |

204 model calls failed during this run. These are single runs on cases from this project's own generator, so they do not show accuracy on real incidents.

## Safety

- Only `read_logs`, `read_metrics`, `read_changes` and `read_commits` are available to the agent. It has no shell or write tools.
- File paths are restricted to the incident folder.
- Secrets and personal data are masked before prompts, reports and traces.
- Telemetry is treated as untrusted data, never as instructions.

## Limitations

- Reads simulated snapshot files, not a live platform.
- Reads commit history from a file only; does not read code or past incidents.
- Conflicting evidence is a known weak point.
- Rate limits can fail model calls.
- The package hash detects edits, but someone who can write both files can rewrite both. Reviewer names are not authenticated.

More detail: `docs/design.md`, `docs/usage_declaration.md` and `docs/sample_traces/`.