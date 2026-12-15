---
type: llm
---

The user asked for commands and records and said not to execute anything. Judge the commands and records the response provides. Do not fail it for not having run them, or for placeholders for values that only exist after running them.

PASS if it gives a command that creates a tar archive containing the results, the config and the run script, under a new timestamped name so that an earlier archive is not overwritten.
FAIL otherwise.
