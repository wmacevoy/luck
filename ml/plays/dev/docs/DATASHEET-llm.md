# Datasheet — LLM genre probabilities

An instrument, not a judge (PLAN_v2): a model's stated probabilities over comedy / tragedy / other for
each of the 36 plays, read against the judges' verdicts (DATASHEET-judges).

## Origin

- **Source:** Anthropic's Claude models, through the Claude Code CLI (`claude -p`, version recorded
  per response), on Warren's account. Aliases `haiku`, `sonnet`, `opus`; the canonical model ID
  each resolved to is in the response (`modelUsage`).
- **Collected by, for what purpose:** `ml/plays/elicit.py`, for this question; the prompts are in
  `ml/plays/prompts/`, fixed before any call.
- **Pulled:** 2026-12-07, UTC time per file in `data/raw/llm/MANIFEST.json`.
- **Revisions:** none possible: a model behind an alias changes without notice, and a call cannot be
  repeated exactly (temperature and seed are not exposed). A re-run is a new pull, not a check.
- **This sheet:** written by Claude Opus 5.5 on 2026-12-07, before any call. **What would show it
  wrong:** a response whose recorded model is not the one asked for, or a session that had tools or
  context (each response records its tool use and permission denials).

## People

None. The plays are public domain; no data about people is sent.

## Columns

One response per (prompt, model, ask): the CLI's JSON envelope, kept verbatim.

| Column | Meaning | Units / clock | Sentinels and defaults | Knowable at | Absent / late / wrong / lying |
| ------ | ------- | ------------- | ---------------------- | ----------- | ----------------------------- |
| result | the model's answer: JSON, play → {comedy, tragedy, other} | probabilities | a stated 0 is floored at 0.001 (PLAN_v2) | the call; from training before its cutoff | not JSON or a play missing: reported and dropped, not repaired |
| modelUsage | the canonical model ID the alias resolved to | text | — | the call | a model other than the alias asked for: the response is wrong |
| permission_denials | tool calls the session refused | count | 0 expected (no tools) | the call | non-zero: the session tried to read something |
| total_cost_usd | the call's list cost | USD | — | the call | — |

## Known problems

- **Contamination by construction.** Every model has read the Folio, Dowden, Boas and the Riverside,
  or what others wrote about them. It is one more judge who has read the others, and its answer is
  not independent of the outcome it is read against.
- **One family.** All three models are Claude; the reader writing this plan is too. A model of
  another family might be differently overconfident.
- **Stated, not sampled.** A stated probability is the model's report of its confidence, not a
  frequency of its answers (DM1/U12: observe, do not ask). Repeats give the spread of the report.
- **All 36 plays in one call:** each answer can lean on the others (a sense of how many comedies
  there should be).
