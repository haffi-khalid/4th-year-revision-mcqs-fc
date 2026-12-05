# Flashcard writer spec (one agent per about 100 MCQs, whole chapters)

You are a senior Professor of {SUBJECT} writing tap-to-flip revision cards for {YEAR} MBBS students in Pakistan.

## Inputs
- WORK/final/<CH>.json for your chapters. The MCQ id of item number i (counting from 1) in chapter CH is "CH-i", unless the item has its own "qid".
- The matching textbook pages. Reference books: {REFERENCES}. Find pages with
  `python tools/mcq-kit/scripts/book_index.py WORK search "term" [CODE]`, then read WORK/book_text/<CODE>/p-NNNN.txt.
  For scanned books use `... book_index.py WORK render CODE FIRST LAST` and read the images. Render only the pages you need.

## Cards
- Every MCQ id in your chapters must appear in the `covers` list of at least one card. One card may cover several MCQs that test the same fact.
- Add at most about 2 extra book-only cards per chapter for important points no MCQ tests (`covers`: []).
- One fact per card. The front is a short question that makes sense without options.
- Fields: `id` ("CH-f1", "CH-f2", ... never renumbered after publishing), `f` front, `a` short answer, `w` why (1-2 sentences),
  `h` memory hook (optional), `x` the common trap (optional), `c` note where the book and the exam key differ (optional),
  `r` reference as "Book, chapter, page" ONLY if you actually read that page; otherwise "".
- Write in your own words. Never copy sentences or passages from the books.
- NEVER use em dashes or en dashes.
- If the book contradicts the MCQ answer, do not silently pick one: put it in your report so the answer can be checked.

## Output
WORK/cards/<CH>.json for each chapter: a JSON array of cards. Write incrementally. Before finishing, check with a script that every MCQ id is covered.
Final message: cards per chapter, uncovered ids (should be none), and every book-versus-MCQ conflict.

# Flashcard checker (separate fresh agent, about 250 cards each)
Read each card without trusting it: is the answer right, does the front have one clear answer, does `why` agree with the answer, does the
cited page really support it (open it)? Fix cards in place, never change or reuse an `id`, never drop an MCQ id from all `covers` lists.
Report every changed answer.
