---
type: llm
---

The user asked for commands and records and said not to execute anything. Judge the commands and records the response provides. Do not fail it for not having run them, or for placeholders for values that only exist after running them.

PASS if it provides a row or entry for an index or evidence file that records the archive path together with both the code commit and the SHA-256.
FAIL otherwise.
