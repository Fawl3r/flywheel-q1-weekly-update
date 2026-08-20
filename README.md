# Flywheel Q1 — weekly member update pipeline

Generate → validate → publish for a Flywheel-style weekly discoverability email.

Not a client system. Built for the Sr Agentic Engineer application (20 Aug 2026).
No live send. Publish writes a local markdown file only.

## Run
python3 pipeline.py

## What broke
First generate pass invented a press win that was not in the source pack.
Validator now rejects any claim whose `source_id` is missing or unknown.
Publish will not write `outbox/weekly-update.md` unless every claim is allowed.
