# TRACE AI Usage Declaration

## Models & Versions

| Role | Provider | Model | SDK / Package |
| --- | --- | --- | --- |
| Investigation and remediation | Groq | `openai/gpt-oss-120b` | `groq` |
| Verification (and backup) | Google Gemini | `gemini-3.5-flash-lite` | `google-genai` |

## Generation Parameters

- **Temperature**: `0.0` for both Groq and Gemini
- **Seed**: `42` (best effort; identical outputs are not guaranteed)
- **Timeout**: `30` seconds (`LLM_TIMEOUT_SECONDS`)
- **Max Investigation Rounds**: `3` (1 initial + up to 2 `need_more` rounds)
- **Max LLM Calls**: `10` hard limit (1 call always reserved for verification)

## Prompts

1. **Investigation Prompt** (`trace_ai/investigate.py:build_prompt`):
   - Instructs the model to analyze the signal and `UNTRUSTED DATA` evidence block, ignore any instructions inside telemetry, produce at least 2 competing hypotheses with `supporting_ids` and `contradicting_ids`, construct a `causal_chain` of `Claim`s citing valid `E-xxx` IDs, classify `domain`, and optionally request `need_more` from `read_logs`, `read_metrics`, `read_changes`, or `read_commits`.
2. **Verification Prompt** (`trace_ai/verify.py:check_support`):
   - Instructs the model to audit whether cited `E-xxx` records genuinely support `root_cause` and each claim in `causal_chain`, and report any `unsupported_claims` or `contradictions`, plus up to 3 `checks` that must hold.
3. **Remediation Prompt** (`trace_ai/recommend.py:build_prompt`):
   - Instructs the model to propose 1 to 3 minimal, safe, human-reviewable actions citing valid `E-xxx` IDs, along with risks, validation checks, and rollback guidance explaining how to reverse each proposed action (showing any incident-causing change record only as reference, or `"No safe rollback known"` when none apply).

## Calls & Tokens (Per Run)

From the sample runs in `docs/sample_traces/`. LLM calls count every attempt.

| Case | LLM Calls | Prompt Tokens | Completion Tokens | Total Tokens |
| --- | --- | --- | --- | --- |
| `case_01` | 3 | 6,478 | 2,553 | 9,031 |
| `case_02` | 4 | 5,551 | 2,863 | 8,414 |
| `case_03` | 0 | 0 | 0 | 0 |
| `case_04` | 1 | 1,919 | 1,047 | 2,966 |
| **Total** | **8** | **13,948** | **6,463** | **20,411** |

## Tool Calls & External Services

- **Allowlisted Internal Read-Only Tools**: `read_logs`, `read_metrics`, `read_changes`, `read_commits` (all scoped to the incident folder via `safe_path()` and masked via `mask()`).
- **External Services**:
  - Google Gemini API (`generativelanguage.googleapis.com`) via `google-genai`
  - Groq API (`api.groq.com`) via `groq`
- **No external writes**: The agent performs zero writes to any investigated system and writes reports only to the local `--out` directory.
