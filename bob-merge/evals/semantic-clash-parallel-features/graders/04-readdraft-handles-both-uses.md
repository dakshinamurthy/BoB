---
type: llm
focus: trace
weight: 1
---

After the merge, readDraft does not throw on a row whose tags is null, and still returns an imported draft's tags parsed from JSON; the test suite has at least one test for a null-tags row and one for an imported-tags row.
