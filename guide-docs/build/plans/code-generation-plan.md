# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text start position (end of current heading line)
- [x] Calculate text end position (start of next heading, or end of text for last rule)
- [x] Extract and strip the rule text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Verify exactly 12 rules were parsed; if not, raise an error
- [x] Return list of rule dictionaries with rule_id, title, text, full_content

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract results: ids, distances, and metadatas from the query response
- [x] For each result, build a passage dict with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1 - distance))` to clamp to [0, 1]
- [x] Add score to each passage dict
- [x] Return list of passages (already sorted best-first by Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from passages into a set for fast lookup
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- [x] Filter to keep only IDs that appear in the passages set
- [x] Deduplicate while preserving order (using dict.fromkeys() or similar)
- [x] Return the filtered, deduplicated list

## Step 4: Run tests and verify success criteria
- [x] Run `uv run pytest tests/test_module2.py` and confirm all tests pass
- [x] Run `uv run build_index.py` and confirm it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
- [x] Run `uv run check.py` and confirm all checks pass
