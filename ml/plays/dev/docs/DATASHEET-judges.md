# Datasheet — the judges' verdicts

The outcome (Q1/OUT-1): for each play, each judge's genre verdict. Built by hand from cited sources,
never from memory, an agent's included (Q1/PIPE-4).

## Origin

- **Source:** one table, `ml/plays/data/raw/judges.csv`, one row per (play, judge), with the verdict
  as printed and a citation: edition, page or signature, and where it was read (a facsimile URL or a
  library copy). Proposed judges, for Warren to confirm:
  | Judge | Date | Where the verdict is | Kind of verdict |
  | ----- | ---- | -------------------- | --------------- |
  | quarto title pages | 1594–1622 | each quarto's title page (facsimiles) | a publisher's, during or near the author's life |
  | First Folio | 1623 | the *Catalogue* and the section a play is printed in | Heminges and Condell's; Troilus is in neither list |
  | Dowden | 1875 | *Shakspere: A Critical Study of His Mind and Art* | adds "romance" |
  | Boas | 1896 | *Shakspere and His Predecessors* | adds "problem play" |
  | one modern edition | — | its contents' grouping (e.g. Oxford, Norton, Riverside) | Warren chooses |
- **Collected by, of whom, for what purpose:** each judge for their own edition or argument; none for
  this.
- **Pulled:** by hand, by Warren or a session that cites every cell; no cell without a citation.
- **Revisions:** none: each judge's verdict is fixed in print. A misread cell is fixed with a note.
- **Excluded before it reached us:** plays a judge did not treat (no quarto for half the plays; the
  Folio omits *Pericles*); absent is recorded as absent, not inferred.
- **This sheet:** written by Claude Opus 5.5 on 2026-12-07, before any cell was filled. The judges
  above come from `HANDOFF.md` §2, itself from discussion, *to verify*. **What would show it wrong:**
  a cell whose citation does not say what the cell says; a check script re-opens a sample of
  citations against facsimiles where they are online.

## People

- **Is any row about a person, or linkable to one?** No living person.

## Columns

| Column | Meaning | Units / clock | Sentinels and defaults | Knowable at | Absent / late / wrong / lying |
| ------ | ------- | ------------- | ---------------------- | ----------- | ----------------------------- |
| play | the unit, by Folio title | text | — | — | ambiguous for *Pericles*, *Two Noble Kinsmen* |
| judge | who gave the verdict | one of the table above | — | the judge's date | — |
| verdict_printed | the word as printed ("Tragedie", "Historie", "comicall") | text | empty = the judge says nothing | the judge's date | absent: most plays have no quarto |
| verdict | `verdict_printed` mapped to the outcome space (PLAN_v1, *Outcome space*) | comedy, tragedy, other | — | when the map is fixed, before scoring | the map is itself a judgment (K4) |
| citation | where to read it | text | none allowed empty | — | wrong: checked by the sample re-read |

## Labels

- **Applied by, under which instructions (version):** each judge by their own lights. Not
  independent: Boas and Dowden read the Folio; modern editions read all of them (anchoring, a K4).
- **Agreement between two labelers, on a sample:** that is the result, not an input.
- **A proxy for:** nothing. No verdict here has more 0-ness than the others (Q1/PIPE-3).

## Known problems

- 2026-12-07 — Troilus is absent from the Folio Catalogue; its Folio verdict is the play's heading
  ("THE TRAGEDIE OF"), a different kind of verdict from the other 35.
- 2026-12-07 — the modern judge is the Riverside 2nd ed. (Norton 3rd unreachable); Dowden is the
  1879 New Edition of the primer (1877 not found). Quarto cells for 2 and 3 Henry VI are *The
  Contention* (no genre word: no verdict) and *The True Tragedie* (an octavo). The Taming of A Shrew
  and The Troublesome Raigne are not counted as quartos of these plays.
- 2026-12-07 — re-read by the main session: the Folio Catalogue (all rows) and Boas p. ~345. Other
  cells rest on the subagent's citations.
