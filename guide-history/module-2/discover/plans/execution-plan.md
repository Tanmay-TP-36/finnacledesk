# Execution Plan - Module 2: Handbook Search

## Files to change

### 1. `build_index.py`
**Change:** Implement `split_into_rules(text)` function  
**Why:** Parse the cleaned handbook text into 12 rule passages, each with rule_id, title, text, and full_content. This function is called by the existing `main()` to prepare passages before embedding.

### 2. `handbook_search.py`
**Change:** Implement `search(question)` function  
**Why:** Given a question string, return the TOP_K most similar passages from the Chroma index, with scores from 0 to 1. This is called by handler.py when processing a message.

**Change:** Implement `found_rule_ids(reply, passages)` function  
**Why:** Extract rule IDs from Gemini's reply and filter them to only those that appear in the search results. This prevents hallucinated rule IDs from becoming citations.

## Work order

1. **Implement `split_into_rules()`** in `build_index.py`
   - Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings
   - Extract rule_id (group 1) and title (group 2) from each match
   - For each rule, slice text from end of heading to start of next heading
   - Strip whitespace from text
   - Build full_content as `f"{rule_id} {title}\n\n{text}"`
   - Return list of dicts

2. **Implement `search()`** in `handbook_search.py`
   - Call `embed_question(question)` to get query vector
   - Call `open_collection()` to get Chroma collection
   - Query collection with the vector and `n_results=TOP_K`
   - Extract ids, distances, and metadatas from query result
   - For each result, build a passage dict with score = `max(0, min(1, 1 - distance))`
   - Return list of passages, already ordered best-first by Chroma

3. **Implement `found_rule_ids()`** in `handbook_search.py`
   - Use `re.findall()` with the RULE_ID pattern to find all rule IDs in the reply
   - Create a set of rule IDs from the passages list for fast lookup
   - Iterate through found IDs in order, keeping only those in the passages set
   - Use a set to track already-seen IDs and avoid duplicates
   - Return list preserving first-mention order

4. **Run tests** to verify all three functions
   - `uv run pytest tests/test_module2.py` - all tests pass
   - `uv run build_index.py` - completes with "Rules indexed: 12"

5. **Test through CLI** to verify end-to-end behavior
   - Test meal question cites FIN-001
   - Test fake rule FIN-099 gets no citation

6. **Run system checks**
   - `uv run check.py` - all checks pass

## Tests to write

No new test files needed. All requirements are covered by the locked test file `tests/test_module2.py`.

## What will NOT be done

- **No changes to the given helpers:** `open_collection()`, `embed_question()`, download, embedding, or storage logic remain unchanged
- **No changes to handler.py or main.py:** The integration code is already written and working
- **No UI changes:** The chat page already displays citations; no UI modifications needed
- **No changes to locked tests:** `tests/test_module2.py` is locked and must not be modified
- **No optimization or caching:** This module implements basic RAG; performance improvements are out of scope
- **No index versioning or updates:** Once built, the index is static until manually rebuilt
