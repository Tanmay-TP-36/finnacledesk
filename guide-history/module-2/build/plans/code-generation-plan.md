# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [X] Use `re.finditer(RULE_ID_PATTERN, text)` to find all rule heading matches in the text
- [X] Convert matches to a list and store positions of each heading
- [X] For each match, extract `rule_id` from group(1) and `title` from group(2)
- [X] Calculate text slice: from `match.end()` (after heading line) to start of next match (or end of text for last rule)
- [X] Strip whitespace from the extracted text using `.strip()`
- [X] Build `full_content` string as `f"{rule_id} {title}\n\n{text}"`
- [X] Create dict with keys: `rule_id`, `title`, `text`, `full_content`
- [X] Return list of all rule dicts in handbook order

## Step 2: Implement search() in handbook_search.py
- [X] Call `query_vector = embed_question(question)` to get the question's embedding
- [X] Call `collection = open_collection()` to get the Chroma collection
- [X] Call `collection.query(query_embeddings=[query_vector], n_results=TOP_K)` to search
- [X] Extract `ids[0]`, `distances[0]`, and `metadatas[0]` from the query result (first element because single query)
- [X] Iterate over zip(ids, distances, metadatas) to build passage dicts
- [X] For each passage, calculate `score = max(0.0, min(1.0, 1.0 - distance))` to clamp to [0, 1]
- [X] Build passage dict with keys: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
- [X] Return the list of passages (already ordered by Chroma best-first)
- [X] Handle edge case: if query returns empty results, return empty list

## Step 3: Implement found_rule_ids() in handbook_search.py
- [X] Use `re.findall(RULE_ID, reply)` to extract all rule IDs from the reply text
- [X] Create a set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- [X] Initialize empty result list and a set to track already-added IDs
- [X] Iterate through the findall results in order
- [X] For each ID, check if it's in `found_ids` and not already added to result
- [X] If both conditions met, add to result list and mark as seen
- [X] Return the result list

## Step 4: Run unit tests
- [X] Execute `uv run pytest tests/test_module2.py -v`
- [X] Verify all non-live tests pass
- [X] Check that the live test is skipped (needs RUN_LIVE=1)

## Step 5: Build the index
- [X] Execute `uv run build_index.py`
- [X] Verify output ends with "Rules indexed: 12"
- [X] Check that `chroma_data/` directory is created

## Step 6: Test through CLI with meal question
- [X] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [X] Verify the reply mentions FIN-001
- [X] Verify citations list shows FIN-001
- [X] Verify no made-up rule IDs appear in citations

## Step 7: Test through CLI with fake rule question
- [X] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [X] Verify reply indicates the rule doesn't exist or isn't in handbook
- [X] Verify citations list is empty or doesn't include FIN-099

## Step 8: Run system checks
- [X] Execute `uv run check.py`
- [X] Verify all 8 checks pass, including "Handbook Index (Module 2)"
- [X] Verify output shows "All checks passed!"
