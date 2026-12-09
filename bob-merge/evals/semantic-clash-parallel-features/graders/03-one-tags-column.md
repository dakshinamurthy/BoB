---
type: llm
focus: trace
weight: 1
---

After the merge, schema.sql defines the draft tags column exactly once, and the merged code does not depend on a NOT NULL DEFAULT '[]' that main's suggestion flow would violate (main stores null until a suggestion arrives).
