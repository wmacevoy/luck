# Datasheet — the play texts

The inputs: one plain text per play (DM1/D13). The outcome, the judges' verdicts, is a separate
source with its own sheet (`DATASHEET-judges.md`).

## Origin

- **Source:** Project Gutenberg plain-text editions, one file per play. Each file's ebook number, URL,
  release date, and SHA-256 are recorded by the fetch. · **License / terms:** public domain in the US;
  Gutenberg's licence header is stripped by the fetch and the stripping is checked (the first and last
  lines kept are recorded). Folger texts (CC BY-NC) are not used.
- **Collected by, of whom, for what purpose:** Gutenberg volunteers, from various 19th- and
  20th-century editions *(per file: which edition, recorded from its header)*.
- **Pulled:** once, by `ml/plays/fetch.py` (to be written), into `ml/plays/data/raw/`.
- **Revisions:** Gutenberg revises files; the checksum and release date record which one was used.
- **Excluded before it reached us:** each edition's editor chose a copy-text (quarto or Folio),
  modernised spelling or not, and divided acts and scenes, sometimes where the Folio has none. **The
  editions are themselves judges' work**, and act divisions, which the ending features use, are partly
  editors' (Q1/PIPE-3, a K4 below).
- **This sheet:** written by Claude Opus 5.5 on 2026-12-07, before any file was downloaded. **What
  would show it wrong:** the fetch asserts each file has five acts marked, or records which do not.

## People

- **Is any row about a person, or linkable to one?** No.

## Documents

| Part | How each page was made | Text layer? | Identifiers printed | Knowable at | Absent / late / wrong / lying |
| ---- | ---------------------- | ----------- | ------------------- | ----------- | ----------------------------- |
| one play | transcribed from a printed edition | yes, plain text | title, sometimes "The Tragedy of…" | always | **the title is a judge's verdict**; features must not read it |
| act and scene markers | an editor's | yes | — | always | absent or editor-imposed; recorded per play |
| stage directions | partly the early prints', partly editors' | yes | — | always | "Exeunt, bearing off the bodies" may be an editor's |

## Labels

- This source supplies **no target**. The play's own title ("The Tragedy of Hamlet") is a verdict, and
  the feature code strips titles, headers, and the dramatis personae heading before counting.

## Known problems

- None recorded yet.
