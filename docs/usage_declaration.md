# TRACE AI Usage Declaration

## Models & Versions

| Role | Provider | Model | SDK / Package |
| --- | --- | --- | --- |
| Primary Investigation & Verification | Google Gemini | `gemini-3.8-flash` (configurable via `GEMINI_MODEL`) | `google-genai` |
| Backup Investigation & Verification | Groq | `openai/gpt-oss-120b` (configurable via `GROQ_MODEL`) | `groq` |

## Generation Parameters

- **Temperature**: `0.0` for Groq; not sent to Gemini
- **Seed**: `42` (best effort; identical outputs are not guaranteed)
- **Timeout**: `30` seconds (`LLM_TIMEOUT_SECONDS`)
- **Max Investigation Rounds**: `3` (1 initial + up to 2 `need_more` rounds)
- **Max LLM Calls**: `8` hard limit (1 call always reserved for verification)

## Prompts

1. **Investigation Prompt** (`trace_ai/investigate.py:build_prompt`):
   - Instructs the model to analyze the signal and `UNTRUSTED DATA` evidence block, ignore any instructions inside telemetry, produce at least 2 competing hypotheses with `supporting_ids` and `contradicting_ids`, construct a `causal_chain` of `Claim`s citing valid `E-xxx` IDs, classify `domain`, and optionally request `need_more` from `read_logs`, `read_metrics`, or `read_changes`.
2. **Verification Prompt** (`trace_ai/verify.py:check_support`):
   - Instructs the model to audit whether cited `E-xxx` records genuinely support `root_cause` and each claim in `causal_chain`, and report any `unsupported_claims` or `contradictions`.

## Calls & Tokens (Per Run)

Call and token records for each run are in `docs/sample_traces/<case>/trace.json`.

| Case | LLM Calls | Prompt Tokens | Completion Tokens | Total Tokens |
| --- | --- | --- | --- | --- |
| `case_01` | see trace | see trace | see trace | see trace |
| `case_02` | see trace | see trace | see trace | see trace |
| `case_03` (false alarm) | `0` | `0` | `0` | `0` |
| `case_04` | see trace | see trace | see trace | see trace |

## Tool Calls & External Services

- **Allowlisted Internal Read-Only Tools**: `read_logs`, `read_metrics`, `read_changes` (all scoped to the incident folder via `safe_path()` and masked via `mask()`).
- **External Services**:
  - Google Gemini API (`generativelanguage.googleapis.com`) via `google-genai`
  - Groq API (`api.groq.com`) via `groq`
- **No external writes**: The agent performs zero writes to any investigated system and writes reports only to the local `--out` directory.
