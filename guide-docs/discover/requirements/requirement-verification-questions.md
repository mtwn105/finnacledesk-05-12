# Requirement Verification Questions - Module 2

## Question 1: Handling malformed handbook sections
If a rule heading in the handbook is missing or malformed (doesn't match the pattern), what should `split_into_rules()` do?

**Options:**
- A. Skip the malformed section silently and continue with valid rules
- B. Log a warning but continue processing
- C. Raise an error and stop (Recommended)
- D. Other (please describe)

**Recommendation:** C - The handbook has 12 rules with a known structure. If the pattern doesn't match, something is wrong with the download or the markdown, and we should fail early rather than index incomplete data.

[Answer]: C

---

## Question 2: Score boundary handling
When converting Chroma's cosine distance to a score (1 - distance), if the calculation produces a value outside 0-1 (due to floating point rounding), should we clamp it?

**Options:**
- A. Yes, clamp to [0.0, 1.0] using max(0.0, min(1.0, score)) (Recommended)
- B. No, trust that Chroma always returns valid distances
- C. Raise an error if score is outside bounds
- D. Other (please describe)

**Recommendation:** A - Floating point arithmetic can produce tiny errors like 1.0000001 or -0.0000001. Clamping ensures the score is always a valid probability-like value for display.

[Answer]: A

---

## Question 3: Rule ID matching strictness in `found_rule_ids()`
When searching for rule IDs in Gemini's reply, should the regex require word boundaries to avoid false matches?

**Options:**
- A. Yes, use word boundaries (\b) so "FIN-001" matches but "XFIN-001X" doesn't (Recommended)
- B. No boundaries needed, just find the pattern anywhere
- C. Only match if the ID appears with specific context (e.g., after "per" or in parentheses)
- D. Other (please describe)

**Recommendation:** A - The given `RULE_ID` pattern already includes `\b` boundaries. This prevents false positives while catching natural citations like "Per FIN-001" or "(FIN-001)".

[Answer]: A

---

## Question 4: Order of duplicate rule IDs
If Gemini cites the same rule ID multiple times in its reply (e.g., "FIN-001... and also FIN-001"), should `found_rule_ids()` include it once or multiple times?

**Options:**
- A. Include each ID only once, at its first position (Recommended)
- B. Include duplicates, preserving the order of all mentions
- C. Include only unique IDs in alphabetical order
- D. Other (please describe)

**Recommendation:** A - The requirement says "in the order the reply first names them." The citation list in the UI would show each rule once anyway, so we deduplicate while preserving first-mention order.

[Answer]: A

---

## Question 5: Empty search results
If a question is so unusual that the search returns passages, but all with very low scores (say, below 0.3), should we still pass them to Gemini?

**Options:**
- A. Yes, always pass the top K passages regardless of score (Recommended)
- B. No, filter out passages below a threshold (e.g., 0.5)
- C. Pass them but add a warning flag
- D. Other (please describe)

**Recommendation:** A - The module's scope is to implement the three functions as specified. `handler.py` already builds confidence levels ("verified" ≥0.7, "partial" otherwise, "unsure" if no rules cited). Filtering by score would be a handler decision, not a search decision.

[Answer]: A

---

## Assumptions

1. **The handbook structure is stable:** The saved copy has exactly 12 rules with headings matching `### **RULE_ID Title**`, and production downloads will maintain this format.

2. **Chroma is correctly configured:** The index was built with cosine similarity (`hnsw:space: cosine`), so distances are in [0, 2] and can be converted to similarity scores.

3. **Gemini cites naturally:** When Gemini references rules, it uses the format "FIN-001" or similar, not creative variations like "fin-001" or "FIN 001". The word-boundary regex will catch standard citations.

4. **No multiline rule IDs:** Rule IDs don't span multiple lines in Gemini's reply, so a single-line regex scan is sufficient.

5. **TOP_K is sufficient:** Five passages (TOP_K=5) provide enough context for typical questions without overwhelming Gemini's prompt.
