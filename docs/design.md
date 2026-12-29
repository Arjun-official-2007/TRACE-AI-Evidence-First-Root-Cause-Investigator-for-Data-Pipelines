# TRACE AI: Design Document

## 1. Problem

Data pipeline alerts often fire on downstream symptoms (for example, `0 rows written`) while the root cause sits earlier in an upstream service: a schema rename, an API rate limit or a config change. Static thresholds also raise false alarms during normal off-peak hours. TRACE AI separates deterministic triage from AI reasoning, and checks the AI's claims against cited evidence.

## 2. Scope

TRACE AI is a read-only agent with a command line and a Streamlit screen. It reads a local incident snapshot (`signal.json`, `logs.jsonl`, `metrics.csv`, `changes.json`, `dependencies.json`, optional `commits.json`) and writes `report.json`, `report.md` and `trace.json`. It does not connect to production systems or apply fixes. All bundled incidents, credentials and dependency graphs are simulated.

## 3. Architecture

1. **Detect and set severity (Python).** False alarms stop here with no LLM calls.
2. **Collect evidence (Python).** Logs, metrics, changes, commits (if present) and upstream services.
3. **Mask secrets and PII (Python).**
4. **Investigate (LLM).** At least two hypotheses and a causal chain, with up to two extra rounds if more evidence is needed.
5. **Verify.** Python checks evidence IDs and time order; the LLM (preferring the alternate provider) checks that claims are supported and lists up to 3 conditions that must hold if the cause is right. A failed condition gives `inconclusive`, as does missing logs with no cited change record. Confidence uses a 4-point rubric (2+ files, cited change/upstream, alternative hypotheses rejected, no missing evidence).
6. **Recommend.** For `diagnosed` incidents, `trace_ai/recommend.py` proposes minimal safe actions with cited evidence IDs, risks, validation checks, deterministic downstream impact (`downstream_of()`), and rollback guidance explaining how to reverse each proposed action while showing any incident-causing change record only as reference (`"No safe rollback known"` if neither actions nor change records exist).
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

- Only `read_logs`, `read_metrics`, `read_changes` and `read_commits` are allowlisted. The agent has no shell or write tools.
- `safe_path()` rejects absolute paths and `..` escapes.
- `mask()` redacts keys, tokens, passwords, connection strings, emails and phone numbers before prompts, reports or traces are created.
- Telemetry is placed in an `UNTRUSTED DATA` block. Disallowed tool requests are rejected and logged.

## 7. Models and observed results

Primary model: `openai/gpt-oss-120b` (Groq). Checker and backup: `gemini-3.5-flash-lite` (Gemini API).

| Case | Service | Result | Severity | Domain | Confidence |
|---|---|---|---|---|---|
| case_01 | orders_transform | diagnosed | critical | schema_contract | medium |
| case_02 | crm_sync | diagnosed | high | config_change | medium |
| case_03 | clickstream_etl | false_alarm | none | none | n/a |
| case_04 | inventory_report | inconclusive | high | data_pipeline | low |

On 42 generated cases (seeds 2000, 2100, 2200):

| Measure | Correct |
|---|---|
| Incident or false alarm | 42 of 42 |
| Status | 40 of 42 |
| Failure domain | 39 of 42 |
| Root cause (keyword check, lenient) | 41 of 42 |
| Wrong with high confidence | 0 |

Failed model calls during the run: 204. Misses:

- seed 2000, case_06_config_change: got inconclusive, unknown
- seed 2100, case_12_conflicting_evidence: got diagnosed, application_code
- seed 2200, case_12_conflicting_evidence: got inconclusive, application_code

These are single runs on simulated cases made by this project's generator. They do not establish accuracy on real incidents.

## 8. Testing

The offline suite (`python -m pytest -v`) uses a fake LLM and makes no external calls. It tests program behavior, not diagnosis quality. Real-model results are compared with `tests/expected.json`.

## 9. Limitations and future work

- Code repositories are read only as a commit list; past incidents are not searched.
- Works on static snapshots (or `simulator/replay.py` into `live/`), not live production connectors.
- Same-time detection depends on having enough history.
- Approval integrity: the SHA-256 hash detects edits to `package.json`, but someone with write access to both `package.json` and `package.sha256` could rewrite both; reviewer names are typed, not authenticated.
- Future work: live read-only connectors, authenticated reviewer identity, and a larger evaluation set.
