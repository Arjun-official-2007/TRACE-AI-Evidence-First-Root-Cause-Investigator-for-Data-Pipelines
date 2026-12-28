# TRACE AI: Evidence-First Root Cause Investigator for Data Pipelines

TRACE AI is a read-only command-line AI agent that investigates data platform incidents from an alert signal and local telemetry (`logs.jsonl`, `metrics.csv`, `changes.json`, `dependencies.json`). It filters out false alarms deterministically, traces upstream dependencies, redacts secrets, generates competing hypotheses with cited evidence IDs, verifies claims and time ordering, and outputs JSON, Markdown, and a full reasoning trace.

> **Simulated Data Notice**: All incident folders under `incidents/` (`case_01` to `case_04`; `case_04` has no logs on purpose) contain **simulated** telemetry, fake credentials, and synthetic dependency graphs created for prototype evaluation.

## Problem

Data pipeline alerts often fire on downstream symptoms (for example, `0 rows written`) while the actual root cause occurred earlier in an upstream service (a schema rename, an API rate limit, or a config change). Naive static thresholds also trigger false alarms during normal off-peak hours. TRACE AI separates deterministic triage from evidence-backed AI reasoning and verification so every claim is traceable and verifiable.

## Flow

```text
signal.json
   │
   ▼
[1. Detect & Severity (Python)] ──(false alarm)──▶ report.json / report.md / trace.json (0 LLM calls)
   │
   ▼ (real incident)
[2. Collect Logs/Metrics/Changes + Upstream Services (Python)]
   │
   ▼
[3. Mask Secrets & PII (Python)]
   │
   ▼
[4. Investigate: 2+ Hypotheses + Causal Chain (LLM)] ◀──(need_more, max 2 extra rounds)──┐
   │                                                                                   │
   └───────────────────────────────────────────────────────────────────────────────────┘
   │
   ▼
[5. Verify IDs & Time Order (Python) + Claim Support (LLM)]
   │
   ▼ (if diagnosed)
[6. Recommend Minimal Safe Fix + Deterministic Impact (LLM + Python)]
   │
   ▼
[7. Build & Hash Approval Package (package.json / package.md / package.sha256)]
   │
   ▼
Human Review (CLI `trace_ai.approval` or Streamlit `ui/app.py`): Approve / Reject / Send back
(Never executes fixes)
```

## Setup

### Local Python (3.12+)

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
# Add your GEMINI_API_KEY and/or GROQ_API_KEY to .env
```

## Run

Run a single incident investigation:

```bash
python -m trace_ai.cli incidents/case_01 --out outputs/case_01
```

Outputs written to `--out`:
- `report.json` — structured `Result` JSON
- `report.md` — human-readable incident report (problem type, severity, root cause, causal chain, confidence, timeline, evidence, hypotheses, missing evidence, downstream impact, rejected causes, and links to `trace.json` and `package.md`)
- `trace.json` — masked reasoning trace of every tool call, LLM call, token count, and per-round hypotheses
- `package.json`, `package.md`, `package.sha256` — tamper-evident approval package (for `diagnosed` incidents)

### Level 2: Streamlit UI, Human Approval, Simulator, and Evaluation

Launch the Streamlit review UI:

```bash
python -m streamlit run ui/app.py
```

Record an approval decision from the CLI:

```bash
python -m trace_ai.approval --out outputs/case_01 --choice approve --reviewer alice --comment "Reviewed"
```

Generate synthetic incidents and run evaluation:

```bash
python -m simulator.generate --out eval/cases --answers eval/answers
python -m eval.run_eval --cases eval/cases --answers eval/answers --out eval/summary.json
```

### Run All 3 Cases With the Real Model and Compare Against `tests/expected.json`

Fake-LLM unit tests do not prove diagnosis quality. With a real API key configured in `.env`, run all 3 cases and compare with `tests/expected.json`:

```bash
python -m trace_ai.cli incidents/case_01 --out outputs/case_01
python -m trace_ai.cli incidents/case_02 --out outputs/case_02
python -m trace_ai.cli incidents/case_03 --out outputs/case_03
python -c "import json; exp=json.load(open('tests/expected.json')); [print(k, '->', (r:=json.load(open(f'outputs/{k}/report.json')))['detection']['is_incident']==v['is_incident'], r['detection']['severity']==v['severity'], (r['diagnosis'] or {}).get('domain', 'none')==v['domain'], (r['diagnosis'] or {}).get('status', 'false_alarm')==v['status']) for k,v in exp.items()]"
```

## Docker

Build the image:

```bash
docker build -t trace-ai .
```

Run against an incident folder mounted read-only (`:ro`), passing your `.env` file:

```bash
docker run --rm --env-file .env \
  -v "$(pwd)/incidents:/app/incidents:ro" \
  -v "$(pwd)/outputs:/app/outputs" \
  trace-ai incidents/case_01 --out outputs/case_01
```

On Windows PowerShell, replace `$(pwd)` with `${PWD}`.

### Docker Compose

With `.env` in place, one command builds and runs `case_01`:

```bash
mkdir -p outputs && docker compose run --build --rm trace-ai
```

For another case, append `incidents/case_04 --out outputs/case_04`. On Linux, if your user ID is not 1000, prefix the command with `UID=$(id -u) GID=$(id -g)` using `env`.

## Tests

Run the offline test suite (uses a fake LLM; zero external API calls):

```bash
python -m pytest -v
```

## Safety

- **Read-only investigation**: Only `read_logs`, `read_metrics`, and `read_changes` are allowlisted in `ALLOWED_TOOLS`. No shell execution or write tools exist for the agent.
- **Path traversal protection**: `safe_path()` rejects absolute paths and `..` escapes outside the incident folder.
- **Secret & PII masking**: `mask()` redacts API keys, tokens, passwords, connection strings, emails, and phone numbers before prompts, reports, or traces are created.
- **Prompt-injection defense**: Telemetry is placed inside an explicit `UNTRUSTED DATA` block, and any disallowed tool requested by the model is rejected and logged in `trace.json`.
- **Verification gate**: Invented evidence IDs, out-of-order timestamps, or unsupported claims automatically downgrade the diagnosis to `inconclusive` with `low` confidence.

## Limitations

- Operates on static local incident snapshots (`signal.json`, `logs.jsonl`, `metrics.csv`, `changes.json`, `dependencies.json`) rather than live production connectors.
- Same-time-of-day false-alarm detection requires at least `MIN_HISTORY_POINTS` (default `3`) earlier-day samples at the same hour; otherwise it falls back to `BASELINE_DEVIATION_THRESHOLD`. When history is available, a `MIN_RELATIVE_CHANGE` floor (default `0.10`, i.e. 10% — a judgement call) prevents tiny jitter on very stable metrics from triggering false alarms while still catching meaningful drops.
- Hard-capped at `MAX_INVESTIGATION_ROUNDS=3` and `MAX_LLM_CALLS=10` to control latency and cost.

## Extra Checks

- Commit records (`commits.json`), when present, are collected as evidence.
- The verifier lists up to 3 conditions that must hold if the root cause is right; a failed one makes the result inconclusive.
