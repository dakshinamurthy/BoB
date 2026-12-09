# Question Ladder

Work an area from the outside in. Ask one rung at a time; move down only when the user's answer on the current rung is right.

| Rung | Ask the user | Prove it with |
|------|--------------|---------------|
| 1. Entry | "Where does <user action> enter the code?" | The route, handler or event listener, file:line |
| 2. Path | "Which files does it pass through, in order?" | A trace: each hop with file:line |
| 3. Data | "What data does it read and write, and where is it stored?" | The model or store, and the line that writes it |
| 4. Decisions | "Which design decision or ADR does this code carry out?" | The `D-N` or ADR and the line that implements it |
| 5. Failure | "What happens when <input is bad / a dependency fails / storage is full>?" | A test that covers it, or run it |
| 6. Trust | "Which inputs here are untrusted, and where are they checked?" | The validation or encoding line |
| 7. Tests | "Which test fails if this line is deleted?" | Delete it in a scratch copy and run the suite, or name the test |
| 8. Change | "To add <next feature>, what changes and what could break?" | The seam, and the tests that would catch a break |

**Predictions.** On rungs 5 and 7, have the user predict before you run anything. A wrong prediction is the most useful result: stay on that rung until the user can explain why.

**Teach-back.** At the end, the user explains the area in their own words. List what they got right, what's wrong or missing (with file:line), and ask about each gap once more.
