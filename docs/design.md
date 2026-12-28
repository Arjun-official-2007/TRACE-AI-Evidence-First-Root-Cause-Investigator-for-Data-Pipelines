# TRACE AI: Design Document

## 1. Problem

Data pipeline alerts often fire on downstream symptoms (for example, `0 rows written`) while the root cause sits earlier in an upstream service: a schema rename, an API rate limit or a config change. Static thresholds also raise false alarms during normal off-peak hours. TRACE AI separates deterministic triage from AI reasoning, and checks the AI's claims against cited evidence.

## 2. Scope

TRACE AI is a read-only command-line agent. It reads a local incident snapshot (`signal.json`, `logs.jsonl`, `metrics.csv`, `changes.json`, `dependencies.json`) and writes `report.json`, `report.md` and `trace.json`. It does not connect to production systems or apply fixes. All bundled incidents, credentials and dependency graphs are simulated.

## 3. Architecture

1. **Detect and set severity (Python).** False alarms stop here with no LLM calls.
2. **Collect evidence (Python).** Logs, metrics, changes and upstream services.
3. **Mask secrets and PII (Python).**
4. **Investigate (LLM).** At least two hypotheses and a causal chain, with up to two extra rounds if more evidence is needed.
5. **Verify.** Python checks evidence IDs and time order; the LLM (preferring the alternate provider) checks that claims are supported. Confidence uses a 4-point rubric (2+ files, cited change/upstream, alternative hypotheses rejected, no missing evidence).
6. **Recommend.** For `diagnosed` incidents, `trace_ai/recommend.py` proposes minimal safe actions with cited evidence IDs, risks, validation checks, deterministic downstream impact (`downstream_of()`), and rollback (`"No safe rollback known"` if no change record is cited).
7. **Approval Package & Human Decision.** `trace_ai/approval.py` writes `package.json`, `package.md`, and `package.sha256`. Reviewers approve, reject, or send back (re-investigating with the comment as `reviewer_note` into a new versioned folder) via CLI or `ui/app.py`. Fixes are never executed.
8. **Report.** JSON, Markdown (linking `trace.json` and `package.md`), and a masked reasoning trace.

## 4. Key design decisions

| Decision | Reason |
|---|---|
| Triage in code, not in the model | Repeatable, and false alarms cost no tokens |
| Evidence IDs on claims | A reader can check each claim against telemetry |
| Competing hypotheses | Alternative causes are tested and can be rejected |
| Failed verification gives `inconclusive`, `low` confidence | Unsupported answers are not presented as findings |
| Caps: 3 investigation rounds, 10 LLM calls | Controls latency and cost while allowing remediation proposal |
| SHA-256 package hash & single decision | Detects edits to `package.json`; prevents double decisions |

## 5. Detection

Values are compared with earlier days at the same hour when at least `MIN_HISTORY_POINTS` (default 3) samples exist. Otherwise `BASELINE_DEVIATION_THRESHOLD` applies. A `MIN_RELATIVE_CHANGE` floor (default 10%, a judgement call) stops small jitter on stable metrics from counting.

## 6. Safety

- Only `read_logs`, `read_metrics` and `read_changes` are allowlisted. The agent has no shell or write tools.
- `safe_path()` rejects absolute paths and `..` escapes.
- `mask()` redacts keys, tokens, passwords, connection strings, emails and phone numbers before prompts, reports or traces are created.
- Telemetry is placed in an `UNTRUSTED DATA` block. Disallowed tool requests are rejected and logged.

## 7. Models and observed results

Configured models: `gemini-3.8-flash` (Gemini API) and `openai/gpt-oss-120b` (Groq).

| Case | Service | Result | Severity | Domain | Confidence |
|---|---|---|---|---|---|
| case_01 | orders_transform | Diagnosed | critical | data_pipeline | high |
| case_02 | crm_sync | Diagnosed | high | data_pipeline | high |
| case_03 | clickstream_etl | False alarm | none | none | n/a |
| case_04 | inventory_report | Inconclusive | high | data_pipeline | low |

In these runs the `gemini-3.8-flash` calls failed with `ServerError`, and every successful response came from `openai/gpt-oss-120b`. Per-run model calls and token counts are recorded in `docs/sample_traces/<case>/trace.json`. These are single runs on simulated data and do not establish general diagnostic accuracy.

## 8. Testing

The offline suite (`python -m pytest -v`) uses a fake LLM and makes no external calls. It tests program behavior, not diagnosis quality. Real-model results are compared with `tests/expected.json`.

## 9. Limitations and future work

- Works on static snapshots (or `simulator/replay.py` into `live/`), not live production connectors.
- Same-time detection depends on having enough history.
- Approval integrity: the SHA-256 hash detects edits to `package.json`, but someone with write access to both `package.json` and `package.sha256` could rewrite both; reviewer names are typed, not authenticated.
- Future work: live read-only connectors, authenticated reviewer identity, and a larger evaluation set.

## Extra Checks

- Commit records (`commits.json`), when present, are collected as evidence.
- The verifier lists up to 3 conditions that must hold if the root cause is right; a failed one makes the result inconclusive.
