# Requirements - Module 2: RAG over the Handbook

## Goal
Enable FinnacleDesk to answer Finance policy questions from the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only real rules as sources—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Parse handbook into searchable rules
`split_into_rules()` must split the handbook markdown into 12 separate rules, each with its `rule_id` (e.g., FIN-001), `title` (e.g., Meals), `text` (the rule's content paragraph), and `full_content` (the combined text that gets embedded). A rule's text runs from the end of its heading to the start of the next heading, so no rule accidentally includes the next one's content.

**Test:** Call `split_into_rules()` with the saved handbook. Verify it returns 12 rules, each with the four fields. Check that FIN-001's text contains "2,500" (its meal limit) but not "FIN-003" (the next rule's ID).

### FR2: Find the most relevant passages
`search()` must return the TOP_K (5) handbook passages closest in meaning to the question, ordered best-match-first. Each passage includes the rule's metadata (rule_id, title, text, source) and a `score` from 0 to 1 showing how well it matches. The score is 1 minus the cosine distance that Chroma returns, clamped to [0.0, 1.0] to handle floating point rounding.

**Test:** Use a fake collection where FIN-003 is closest to the query vector. Verify `search()` returns FIN-003 first with a score above 0.99. Verify all scores are between 0 and 1, and passages are sorted best-first.

### FR3: Filter out fabricated rule IDs
`found_rule_ids()` must return only the rule IDs that appear both in Gemini's reply and in the passages the search actually found, in the order the reply first mentions them. If the reply cites FIN-001 (which the search found) and FIN-099 (which doesn't exist), only FIN-001 is returned. Each ID appears at most once.

**Test:** Give `found_rule_ids()` a reply mentioning FIN-099 and FIN-001, with passages containing only FIN-001 and FIN-003. Verify it returns `["FIN-001"]`.

## Guardrails

### GR1: No invented sources
The desk must never show a rule ID as a source unless the handbook search found that rule. This prevents Gemini from citing nonexistent rules like FIN-099, which would mislead users and damage trust in the system.

**Enforcement:** `found_rule_ids()` checks every rule ID in Gemini's reply against the list of passages from the search. Only IDs present in both lists are returned to `handler.py` for display.

**Test:** Mock Gemini to return a reply citing FIN-099 (fake) and FIN-001 (real). Verify the citations list includes only FIN-001.

### GR2: Complete handbook indexing
The handbook must split into exactly 12 rules. If fewer rules are found (indicating a malformed download or parsing error), `split_into_rules()` must raise an error rather than silently indexing incomplete data.

**Enforcement:** After splitting, check that the number of rules equals 12. If not, raise an error with a clear message.

**Test:** `uv run build_index.py` ends with "Rules indexed: 12", confirming all rules were parsed and stored.

### GR3: Valid similarity scores
Every passage's score must be a valid number between 0.0 and 1.0. This ensures the UI can display confidence levels correctly and prevents crashes from unexpected values.

**Enforcement:** After computing `score = 1 - distance`, clamp it to [0.0, 1.0] using `max(0.0, min(1.0, score))`.

**Test:** The test suite verifies all scores in search results are within [0.0, 1.0].

## Summary
This module makes the desk answer questions from the handbook, not from Gemini's training data. It splits the handbook into 12 rules, searches them by meaning using embeddings, and shows only real rule IDs as sources. The three functions—`split_into_rules()`, `search()`, and `found_rule_ids()`—work together to ensure every citation is verifiable and every answer is grounded in the company's actual policy.
