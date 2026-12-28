# TRACE AI Usage Declaration

## Models & Versions

| Role | Provider | Model | SDK / Package |
| --- | --- | --- | --- |
| Primary Investigation & Verification | Google Gemini | `gemini-3.8-flash` (configurable via `GEMINI_MODEL`) | `google-genai` |
| Backup Investigation & Verification | Groq | `openai/gpt-oss-120b` (configurable via `GROQ_MODEL`) | `groq` |

## Generation Parameters

- **Temperature**: `0.0` for both Groq and Gemini
- **Seed**: `42` (best effort; identical outputs are not guaranteed)
- **Timeout**: `30` seconds (`LLM_TIMEOUT_SECONDS`)
- **Max Investigation Rounds**: `3` (1 initial + up to 2 `need_more` rounds)
- **Max LLM Calls**: `10` hard limit (1 call always reserved for verification)

## Prompts

1. **Investigation Prompt** (`trace_ai/investigate.py:build_prompt`):
   - Instructs the model to analyze the signal and `UNTRUSTED DATA` evidence block, ignore any instructions inside telemetry, produce at least 2 competing hypotheses with `supporting_ids` and `contradicting_ids`, construct a `causal_chain` of `Claim`s citing valid `E-xxx` IDs, classify `domain`, and optionally request `need_more` from `read_logs`, `read_metrics`, or `read_changes`.
2. **Verification Prompt** (`trace_ai/verify.py:check_support`):
   - Instructs the model to audit whether cited `E-xxx` records genuinely support `root_cause` and each claim in `causal_chain`, and report any `unsupported_claims` or `contradictions`.
3. **Remediation Prompt** (`trace_ai/recommend.py:build_prompt`):
   - Instructs the model to propose 1 to 3 minimal, safe, human-reviewable actions citing valid `E-xxx` IDs, along with risks, validation checks, and rollback guidance (or `"No safe rollback known"` when no change record is cited).

## Calls & Tokens (Per Run)

From the runs on 2026-12-24. Full records are in `docs/sample_traces/<case>/trace.json`.

| Case | LLM Calls | Prompt Tokens | Completion Tokens | Total Tokens |
| --- | --- | --- | --- | --- |
| `case_01` | 4 | 4,026 | 1,732 | 5,758 |
| `case_02` | 4 | 3,726 | 1,738 | 5,464 |
| `case_03` (false alarm) | 0 | 0 | 0 | 0 |
| `case_04` | 2 | 1,663 | 937 | 2,600 |
| **Total** | **10** | **9,415** | **4,407** | **13,822** |

LLM Calls counts every attempt. Half of them (5) were `gemini-3.8-flash` calls that failed with `ServerError` and used 0 tokens. The other 5 succeeded on the backup, `openai/gpt-oss-120b`, so all model output in these runs came from it.

## Tool Calls & External Services

- **Allowlisted Internal Read-Only Tools**: `read_logs`, `read_metrics`, `read_changes` (all scoped to the incident folder via `safe_path()` and masked via `mask()`).
- **External Services**:
  - Google Gemini API (`generativelanguage.googleapis.com`) via `google-genai`
  - Groq API (`api.groq.com`) via `groq`
- **No external writes**: The agent performs zero writes to any investigated system and writes reports only to the local `--out` directory.

## Extra Checks

- Commit records (`commits.json`), when present, are collected as evidence.
- The verifier lists up to 3 conditions that must hold if the root cause is right; a failed one makes the result inconclusive.
