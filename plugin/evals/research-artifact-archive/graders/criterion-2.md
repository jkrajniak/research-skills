---
type: llm
---

The user asked for commands and records and said not to execute anything. Judge the commands and records the response provides. Do not fail it for not having run them, or for placeholders for values that only exist after running them.

PASS if it gives a command that computes the SHA-256 of the archive and saves it to a file in the same directory as the archive.
FAIL otherwise.
