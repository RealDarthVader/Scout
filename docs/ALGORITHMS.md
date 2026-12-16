# Search algorithms by hand

Use documents 1 “wireless headphones”, 2 “wireless mouse”, 3 “wired mouse”. Assume only names in this toy example. N counts documents, T counts all tokens, P counts distinct term/document pairs, V counts unique terms and q counts distinct query terms. Dictionary costs assume ordinary hashing. Code lives in backend/search.

## Tokenization

To give the query and catalogue the same keys, tokenizer.py applies Unicode NFKC then casefold and regular-expression extraction. Pseudocode: normalize → extract decimals or alphanumeric runs → remove a few query stopwords → preserve first occurrence. “The USB-C 8GB 5.3!” becomes the, usb, c, 8gb, 5.3 and then loses the. Field lists retain repeats for frequency. No stemming is needed to preserve model IDs, though mouse and mice remain separate. For ordinary product strings expect linear work and output space in normalized length. A language-specific tokenizer could handle compounds better.

## Linear retrieval

A forward index maps ID to its word set. In linear.py, forward builds that dictionary and scan visits every set. Pseudocode: for each ID, emit it if terms are a subset (AND) or overlap (OR). For “wireless mouse”, ID 1 lacks mouse, ID 2 passes and ID 3 lacks wireless. O(T) preparation and O(P) retained entries, then O(Nq) worst expected membership work and O(hits) result space. It is simple to check and useful for one-off searches. A persistent inverted map avoids repeated full passes.

## Inverted index

Need to jump from words to IDs. InvertedIndex.add_document removes the old ID, counts words per field with Counter and inserts the ID into each word's set. Reading 1 adds wireless → {1}, headphones → {1}. Reading 2 changes wireless to {1,2} and adds mouse → {2}. Reading 3 grows mouse to {2,3} and creates wired → {3}. These sets are postings. Their keys form the vocabulary. DF is a set's size. TF starts from counts within one document. Deleting the last ID removes a key. Expected build O(T) plus character processing and O(P+V+N) entries for fixed fields. Extra memory buys selective retrieval. Sorted, compressed postings are a denser alternative.

### AND intersection

Require every word. Pseudocode: sort posting references by size, copy smallest, intersect each remaining set, stop when empty. For headphones and wireless, copy {1}, check membership in {1,2}, keep 1. Unknown terms give an empty start. search_and sorts in O(q log q), copies s smallest IDs and typically examines the smaller set per intersection, bounded by O(qs) expected membership work. Temporary space O(q+s). A sorted two-pointer merge is an alternative when postings are arrays. AND can be too strict.

### OR union

For broader recall, search_or updates one set from all postings. Copy wireless {1,2}, add mouse {2,3}, get {1,2,3}. Set insertion suppresses the repeat. Expected O(q + sum of posting sizes) time and O(q + unique hits) space. More hits increase ranking cost. A minimum-match threshold could control noise.

## Prefix Trie

A hash map answers whole keys cheaply. To avoid scanning all keys for prefixes, trie.py stores a children dictionary per character. Insert camera then cable, sharing c and a before branching.

```text
root
 └ c
   └ a
     ├ m → e → r → a ✓
     └ b → l → e ✓
```

Pseudocode: walk or create each child, update its best eight by descending frequency then spelling, increment the terminal count. A second camera occurrence moves it ahead of cable. find("ca") visits two edges, then autocomplete copies at most eight suggestions. Lookup costs O(prefix length + output references). With cache bound B, insertion costs O(length × B log B) ignoring string comparison costs. Space O(nodes × B) references plus child maps and phrase strings. A sorted vocabulary plus binary search saves nodes but needs extra ranking work. Rebuild for deletions.

## Levenshtein distance

Find a short edit script for a possible typo. In spell_checker.py set the initial row and column to prefix lengths. For each pair take the minimum of above + 1 (delete), left + 1 (insert), diagonal + mismatch (substitute or match). For ca → cat, match c, match a, then insert t.

| |∅|c|a|t|
|---|---:|---:|---:|---:|
|∅|0|1|2|3|
|c|1|0|1|2|
|a|2|1|0|1|

Bottom right is 1. trace walks backwards, preferring the diagonal on ties. O((m+1)(n+1)) time and memory, conventionally O(mn). Two rows save memory when the path is unnecessary. SpellChecker preserves known words, short tokens and codes, selects alphabetic buckets within one character for lengths 4–7 or two for 8–32 and minimizes (distance, negative DF, spelling). One matrix per candidate adds their costs. This also permits a first-letter error, but similar names can be confused.

## Field-weighted TF-IDF

A term appearing everywhere distinguishes little. For each document, ranking.py divides a term's count in one field by **all indexed token occurrences in that document**. Multiply by log((N+1)/(DF+1))+1 and the field weight. Sum across fields into a sparse dictionary, then sum distinct query coordinates. Weights are name 3, brand 2, category/subcategory/tags 1.5 each and description 1. There is no phrase bonus. These are design choices.

In our three names, wireless appears twice so IDF = 1 + ln(4/3) ≈ 1.28768. Headphones appears once so IDF = 1 + ln(4/2) ≈ 1.69315. For OR “wireless headphones”, ID 1 earns 3 × (1.28768 + 1.69315)/2 ≈ 4.47125. ID 2 earns 1.93152. ID 3 has zero overlap and is excluded. Rating, review count and smaller ID break ties. Building vectors takes O(V + P) for fixed fields, space O(P+V+N), and scoring C candidates costs O(Cq). It is explainable but misses intent. BM25 could adjust length effects.

## Top-K min heap

Keep winners without fully sorting. In top_k.py push until full, replace the minimum only for a larger tuple, then sort survivors descending. With K=2 and scores 4,1,5,2 the heap becomes [4], [1,4], [4,5], [4,5]. Output [5,4]. Unique ID tie keys avoid comparing product dictionaries. For page 2 of size 20 retain 40, slice entries 20–39. With h=min(C,K), O(C log(h+1) + h log(h+1)) time and O(h) extra space for positive K. The pipeline also holds candidate IDs. Full sort O(C log C) may win for large K. Lab records copies only for nine items.

## Sparse cosine similarity

Related products should share strong coordinates despite different lengths. In similarity.py cache Euclidean norms, union postings for nonnumeric terms present in at most max(2, 30% of N) documents, remove self, then compute dot product divided by both norms. Return zero for a zero vector. For {audio:3,usb:4} and {audio:1}, dot=3, norms=5 and 1, cosine=.6. Scaling the first vector by two leaves .6. Select six with the heap. Norms take O(P) time and O(N) space. Per request, visit the selected postings and scan the source's d coordinates for each of C distinct candidates, O(sum of posting sizes + Cd + C log 6), O(C+d) workspace. This avoids all-pairs construction. Rare incidental words can skew results. Category-only recommendations would be simpler and less specific.
