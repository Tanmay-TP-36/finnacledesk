# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, should the text of a rule include any blank lines that appear immediately before the next rule's heading?

A. Yes, include all blank lines up to the next heading  
B. No, strip trailing blank lines from each rule's text  
C. Keep exactly one blank line at the end  
D. Other (please describe)

**Recommended:** B  
**Reason:** Cleaner passages for embedding, and the tests check that "FIN-003" (the next rule's ID) doesn't appear in FIN-001's text, which means no heading leakage.

[Answer]:

---

## Question 2: Score clamping for negative distances
Chroma can return negative cosine distances in edge cases. Should the score (1 - distance) be clamped to stay between 0 and 1?

A. Yes, clamp to [0, 1] using max(0, min(1, score))  
B. No, let scores go negative or above 1 if that's what Chroma returns  
C. Raise an error if the score is out of range  
D. Other (please describe)

**Recommended:** A  
**Reason:** The rule says "kept between 0 and 1" and the tests check `0.0 <= s <= 1.0`.

[Answer]:

---

## Question 3: Rule ID matching in found_rule_ids
When searching for rule IDs in the reply, should the search be case-sensitive?

A. Yes, only match exact case (FIN-001 matches, fin-001 does not)  
B. No, match case-insensitively  
C. Normalize both to uppercase before matching  
D. Other (please describe)

**Recommended:** A  
**Reason:** The handbook and the given RULE_ID pattern both use uppercase letters, and Gemini will likely cite them exactly as given in the passages.

[Answer]:

---

## Question 4: Order of found_rule_ids
When a reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also see FIN-001."), should the list contain duplicates or just the first occurrence?

A. No duplicates, return each rule ID once  
B. Include duplicates for each mention  
C. Return in order of passage score, not reply order  
D. Other (please describe)

**Recommended:** A  
**Reason:** The rule says "in the order the reply first names them", which means first occurrence only. The handler uses the list to pick citations, and duplicates would create duplicate citations.

[Answer]:

---

## Question 5: Empty search results
If the handbook index is empty or Chroma returns no results, should `search()` return an empty list or raise an error?

A. Return an empty list  
B. Raise an error  
C. Return a default message passage  
D. Other (please describe)

**Recommended:** A  
**Reason:** The handler already checks `if passages:` and handles the empty case gracefully by calling Gemini without handbook context. An error would break that flow.

[Answer]:

---

## Question 6: Rule splitting edge case
If the handbook text contains a line that looks like a rule heading (matches the pattern) but is not actually at the start of a line or is inside a code block, should it be treated as a rule boundary?

A. Yes, split on every pattern match regardless of context  
B. No, only split on headings that are properly formatted Markdown headings  
C. Use the regex MULTILINE flag to match only line-start patterns  
D. Other (please describe)

**Recommended:** C  
**Reason:** The given RULE_ID_PATTERN already has `re.MULTILINE` flag in its usage context, and the handbook is clean Markdown with proper heading structure.

[Answer]:

---

## Assumptions

Based on reading the code and tests, I am assuming:

1. **The handbook structure is stable**: Every rule has a heading that matches `### \*\*([A-Z]+-\d{3}) (.+?)\*\*`, and the handbook contains exactly 12 such rules.

2. **The embedder and Chroma work as given**: `embed_question()` and `open_collection()` are correct implementations that I will not modify.

3. **TOP_K is sufficient**: The constant TOP_K=5 is the right number of passages to return; I won't change it.

4. **Chroma query returns lists**: The Chroma `query()` method returns a dict with keys like 'ids', 'distances', 'metadatas', each containing a list (one list because we're doing a single query).

5. **UTF-8 encoding throughout**: All text processing assumes UTF-8 encoding for the handbook.

6. **No partial rule matches**: If a rule ID appears as part of another word (e.g., "CONFIN-001"), it should not be matched. The RULE_ID pattern `\b[A-Z]+-\d{3}\b` with word boundaries handles this.

Please review these assumptions. If any are incorrect, let me know before I write the requirements document.
