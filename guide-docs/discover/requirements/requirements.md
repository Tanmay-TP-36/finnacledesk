# Requirements - Module 2: Handbook Search (RAG)

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of Gemini's general knowledge. The desk searches the handbook for rules relevant to the question, gives those rules to Gemini as context, and shows as sources only the rules that the search actually found. This prevents hallucinated rule IDs (like FIN-099, which doesn't exist) from appearing as citations.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**Function:** `split_into_rules(text)` in `build_index.py`

The handbook text is split into 12 individual rule passages, one per rule. Each rule starts with a heading that matches the pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` (for example, `### **FIN-001 Meals**`). A rule's text runs from the end of its heading line to the start of the next rule's heading (or to the end of the handbook), with leading and trailing whitespace stripped.

**Returns:** A list of dicts, in handbook order, each with:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule title (e.g., "Meals")
- `text`: the rule's content paragraph(s)
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` (this is what gets embedded)

### FR2: Search the index for relevant passages
**Function:** `search(question)` in `handbook_search.py`

Given a question, return the TOP_K (5) handbook passages most similar to the question, ordered best-match first. The function embeds the question using `embed_question()`, queries the Chroma collection using `open_collection()`, and converts Chroma's cosine distances to similarity scores.

**Returns:** A list of up to 5 dicts, each with:
- `rule_id`, `title`, `text`, `source`: copied from the passage's Chroma metadata
- `score`: similarity from 0 to 1, calculated as `1 - distance`, clamped to [0, 1]

If the index is empty or returns no results, return an empty list.

### FR3: Filter citations to verified rule IDs only
**Function:** `found_rule_ids(reply, passages)` in `handbook_search.py`

Extract all rule IDs mentioned in Gemini's reply, then keep only those that appear in the passages list (meaning the search actually found them). Return them in the order the reply first mentions each one, with no duplicates.

**Returns:** A list of rule ID strings (e.g., `["FIN-001", "FIN-003"]`)

This is plain Python string processing with regex matching using the RULE_ID pattern `\b[A-Z]+-\d{3}\b`. No AI call is made. A rule ID the search didn't find is never in the returned list.

## Guardrails

**G1: No hallucinated sources**  
A rule ID that Gemini invents (such as FIN-099, which doesn't exist in the handbook) must never appear in the citations list shown to the user. The desk achieves this by filtering the reply's rule IDs against the passages that the search actually returned.

**Enforced by:** `found_rule_ids()` returns only IDs present in the `passages` list. The handler uses this filtered list to build the citations.

**G2: Score accuracy**  
Similarity scores must stay between 0 and 1, even if Chroma returns negative or out-of-range distances. Users rely on scores to judge confidence.

**Enforced by:** `search()` clamps each score using `max(0, min(1, score))`.

**G3: No duplicate citations**  
If a reply mentions the same rule multiple times, it appears in citations only once.

**Enforced by:** `found_rule_ids()` returns each rule ID at most once, in order of first mention.

**G4: Rule boundaries are clean**  
When splitting the handbook, each rule contains only its own text. A rule must not include the next rule's heading or ID.

**Enforced by:** `split_into_rules()` stops each rule's text at the start of the next heading, before the pattern match.

## Testing

**Test 1: Handbook splits into 12 rules**  
Run `split_into_rules()` on the saved handbook. Expect 12 rules with distinct IDs matching `[A-Z]+-\d{3}`.  
Verified by: `test_the_handbook_splits_into_its_12_rules()`

**Test 2: Each rule has correct structure**  
Check that FIN-001 has title "Meals", its text contains "2,500", and doesn't contain "FIN-003" (the next rule).  
Verified by: `test_each_rule_has_its_id_title_and_text()`

**Test 3: Search returns passages best-match first**  
Using a fake index with known vectors, search() returns the closest passage first with a score near 1.  
Verified by: `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()`

**Test 4: Scores are in valid range**  
All returned scores are between 0 and 1.  
Verified by: `test_passages_are_best_first_with_all_their_fields()` checks `0.0 <= s <= 1.0`

**Test 5: Only found rule IDs are kept**  
When a reply mentions FIN-099 (fake) and FIN-001 (real), only FIN-001 is in the filtered list.  
Verified by: `test_only_rule_ids_the_search_found_are_kept()`

**Test 6: Handler filters citations**  
When handler receives a reply mentioning FIN-099 and FIN-001, but search found only FIN-001, citations list contains only FIN-001.  
Verified by: `test_a_made_up_rule_is_never_shown_as_a_source()`

**Test 7: Build index completes with 12 rules**  
Run `uv run build_index.py` and check output ends with "Rules indexed: 12".  
Manual verification using command output.

**Test 8: Real search finds FIN-001 for meal questions**  
Ask "What is my meal limit?" through the CLI and verify FIN-001 appears in citations.  
Manual verification: `uv run ask.py "What is my meal limit?" --as E012`

**Test 9: Fake rule IDs get no citations**  
Ask about FIN-099 and verify no citation appears for it.  
Manual verification: `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Test 10: All system checks pass**  
Run `uv run check.py` and all lines pass, including the handbook index check.  
Manual verification using command output.
