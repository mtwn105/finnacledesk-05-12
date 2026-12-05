# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text)`

**What it does:** Parses the cleaned handbook markdown into 12 rule dictionaries. Uses the given `RULE_ID_PATTERN` regex to find each rule's heading (e.g., `### **FIN-001 Meals**`), extracts the rule_id and title from the regex groups, and captures the text from the end of the heading to the start of the next heading.

**Why:** The handbook is a single markdown file. To search it by rule, we need to split it into separate passages that Chroma can store and retrieve individually.

### 2. `handbook_search.py`
**Function:** `search(question)`

**What it does:** Calls `embed_question()` to convert the question into a vector, then queries the Chroma collection (via `open_collection()`) to find the TOP_K closest passages. Converts each passage's cosine distance to a score (1 - distance, clamped to [0.0, 1.0]) and returns a list of dicts with rule_id, title, text, source, and score.

**Why:** This is the retrieval step of RAG. We find handbook rules that are semantically similar to the user's question, so Gemini can answer from those rules instead of from its training data.

**Function:** `found_rule_ids(reply, passages)`

**What it does:** Uses the given `RULE_ID` regex to find all rule IDs mentioned in Gemini's reply, then filters them to keep only IDs that appear in the passages list. Returns them in the order the reply first mentions them, with no duplicates.

**Why:** Gemini sometimes cites nonexistent rules like FIN-099. This function ensures the desk shows only real sources that the search found, maintaining trust and verifiability.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py`
   - Verifies `split_into_rules()` produces 12 rules with correct structure
   - Verifies `search()` returns passages sorted by score, best first
   - Verifies `found_rule_ids()` filters out made-up IDs
   - Uses fake embeddings and a throwaway Chroma collection (no API key needed)

2. **Build the index:** `uv run build_index.py`
   - Downloads (or uses saved) handbook, splits it, embeds each rule, stores in Chroma
   - Should end with "Rules indexed: 12"

3. **Ask questions via CLI:** `uv run ask.py`
   - Test real retrieval with questions like "What is my meal limit?"
   - Verify citations list only includes real rule IDs from the search

4. **Code quality:** `uv run check.py`
   - Runs ruff linter to ensure code style is consistent

## What We Will Not Do

- **No changes to the given helpers:** `open_collection()`, `embed_question()`, the download logic, or the embedding logic in `build_index.py` are already complete and tested.

- **No changes to the handler or UI:** `handler.py` already calls `search()` and `found_rule_ids()` correctly. The chat page UI already displays citations and confidence levels.

- **No changes to the locked test file:** `tests/test_module2.py` is the acceptance test; we implement code to pass it, not modify it.

- **No new libraries:** We use the existing stack (chromadb 1.5.9, google-genai, tenacity, langsmith). The pinned versions are correct.

## Order of Work

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run all tests and verify success criteria
