# Holdout practicing

## Test cases:
### Test case 1.
Input:
Hey, I need to pick up my parcel at the lobby today at 5:15 PM, and don't forget the team retro this Friday at 10am.

Output:
Tasks prepared for the Reminders app:

1. Pick up parcel at the lobby
Date: 2026-12-24
Time: 17:15
Early reminder: 5 minutes before
Priority: Low

2. Team retro
Date: 2026-12-25
Time: 10:00
Early reminder: 5 minutes before
Priority: Low

### Test case 2.
Input: Set a high priority reminder for Dec 30 at quarter past 4 in the afternoon to renew my passport, and ping me 1 hour before.

Output:
Tasks prepared for the Reminders app:

1. Renew passport
Date: 2026-12-30
Time: 16:15
Early reminder: 1 hour before
Priority: High

### Test case 3.
Input: Remind me to stretch at 15:00 tomorrow, and also set one for 18:30.

Output:
Tasks prepared for the Reminders app:

1. Stretch
Date: 2026-12-25
Time: 15:00
Early reminder: 5 minutes before
Priority: Low

2. Stretch
Date: 2026-12-25
Time: 18:30
Early reminder: 5 minutes before
Priority: Low

## Table Compare

Reference `<current_date>`: `2026-12-24` (Thursday)

### Test Outputs by Prompt

#### Test case 1
- **P01 (`make-todolist-prompt.md`):**
```text
Tasks prepared for the Reminders app:
1. Pick up parcel at the lobby
- Date: 2026-12-24
- Time: 17:15
- Early reminder: 5 minutes before
- Priority: Low

2. Team retro
- Date: 2026-12-25
- Time: 10:00
- Early reminder: 5 minutes before
- Priority: Low
```

- **P02 (`make-todolist-v2-prompt.md`):**
```text
Tasks prepared for the Reminders app:
1. Pick up parcel at the lobby
- Date: 2026-12-24
- Time: 17:15
- Early reminder: 5 minutes before
- Priority: Low

2. Team retro
- Date: 2026-12-25
- Time: 10:00
- Early reminder: 5 minutes before
- Priority: Low
```

#### Test case 2
- **P01 (`make-todolist-prompt.md`):**
```text
Tasks prepared for the Reminders app:
1. Renew passport
- Date: 2026-12-30
- Time: 16:15
- Early reminder: 1 hour before
- Priority: High
```

- **P02 (`make-todolist-v2-prompt.md`):**
```text
Tasks prepared for the Reminders app:
1. Renew passport
- Date: 2026-12-30
- Time: 16:15
- Early reminder: 1 hour before
- Priority: High
```

#### Test case 3
- **P01 (`make-todolist-prompt.md`):**
```text
Tasks prepared for the Reminders app:
1. Stretch
- Date: 2026-12-25
- Time: 15:00
- Early reminder: 5 minutes before
- Priority: Low

2. Stretch
- Date: 2026-12-25
- Time: 18:30
- Early reminder: 5 minutes before
- Priority: Low
```

- **P02 (`make-todolist-v2-prompt.md`):**
```text
Tasks prepared for the Reminders app:
1. Stretch
- Date: 2026-12-25
- Time: 15:00
- Early reminder: 5 minutes before
- Priority: Low

2. Stretch
- Date: 2026-12-25
- Time: 18:30
- Early reminder: 5 minutes before
- Priority: Low
```

---

### Comparison Table

| Dimension | Expected (`output.md`) | P01 (`make-todolist-prompt.md`) | P02 (`make-todolist-v2-prompt.md`) | Notes |
| --- | --- | --- | --- | --- |
| **Test case 1: Date & Time accuracy** | `2026-12-24 17:15`, `2026-12-25 10:00` | Pass (`2026-12-24 17:15`, `2026-12-25 10:00`) | Pass (`2026-12-24 17:15`, `2026-12-25 10:00`) | Both resolve `"today"` and `"this Friday"` accurately from `2026-12-24`. |
| **Test case 2: Natural time & overrides** | `2026-12-30 16:15`, `1 hour before`, `High` | Pass (`2026-12-30 16:15`, `1 hour before`, `High`) | Pass (`2026-12-30 16:15`, `1 hour before`, `High`) | Both parse `"quarter past 4 in the afternoon"` -> `16:15` and apply overrides. |
| **Test case 3: Ellipsis / shared task** | Two `Stretch` tasks on `2026-12-25` (`15:00`, `18:30`) | Pass (`15:00`, `18:30` on `2026-12-25`) | Pass (`15:00`, `18:30` on `2026-12-25`) | Both carry over `"Stretch"` and `"tomorrow"` to the second time (`18:30`). |
| **Output formatting** | No `- ` bullet prefix; blank line after header | Uses `- ` prefix before fields; no blank line after header | Uses `- ` prefix before fields; no blank line after header | Both P01 and P02 strictly follow `<output_format>`; `output.md` reference omits `- `. |
| **Title conciseness** | `Pick up parcel at the lobby`, `Renew passport` | Good (may occasionally keep `"my"`) | Very consistent | P02 few-shot examples reinforce concise action titles without possessive pronouns. |
| **Prompt consistency / bugs** | N/A | Clean | Has minor typos in prompt (`<None High Low Medium \|>`, and `2026-11-11` in Examples 1 & 3 despite `<current_date>2026-12-24</current_date>`) | Fixing the date mismatch in P02's few-shot examples will prevent date-resolution drift. |


