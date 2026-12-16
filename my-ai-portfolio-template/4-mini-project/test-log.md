# Test Log — Social Engagement Studio

**Status:** Not run by the assistant, per the implementation-only request. Execute each case locally and replace `Not run` with `Pass` or `Fail` plus a short observation. Do not mark tests passed without running them.

| ID | Test input / action | Expected result | Result | Observation |
|---|---|---|---|---|
| T01 | Upload `data/sample_posts.csv` | CSV preview appears; rows load; engagement score equals likes + comments + shares | Not run | |
| T02 | Upload a zero-byte CSV | Clear empty-file error; app stops before analysis | Not run | |
| T03 | Upload CSV with headers only | Clear no-data-rows error | Not run | |
| T04 | Upload CSV missing `shares` | Error names the missing required column | Not run | |
| T05 | Upload a non-CSV file renamed `.csv` | Read/parse error shown clearly | Not run | |
| T06 | Include a post with likes/comments/shares all zero | Score is zero; row remains in analysis and does not crash charts | Not run | |
| T07 | Include emoji-only caption `🧡✨🙌🔥` | Caption length/pattern calculation works; no hashtags/questions detected | Not run | |
| T08 | Include negative engagement count | Validation error names the affected count column | Not run | |
| T09 | Include an invalid date for every row | Clear date validation error | Not run | |
| T10 | Include an invalid time for every row | Clear time validation error | Not run | |
| T11 | Run generation without `GROQ_API_KEY` | UI explains how to configure key; no secret is exposed | Not run | |
| T12 | Configure valid key and request ideas | Up to five validated JSON ideas display and download | Not run | |
| T13 | Simulate API/network/model error | Clear UI error message; app remains usable | Not run | |
| T14 | Return empty or malformed model output (mock/manual test) | Empty/invalid output is rejected with a clear UI error | Not run | |
| T15 | Inspect outgoing generation prompt | Only top 10 selected rows and computed pattern summary are included; full CSV is not sent | Not run | |
| T16 | Compare captions with source posts | Generated captions are not word-for-word copies; document any near-duplicates | Not run | |
| T17 | Review generated hashtags | No sensitive or misleading hashtags; record any that require editing | Not run | |
| T18 | Check type/day/hour charts | Aggregates match independently calculated pandas values | Not run | |

## Prompt change and re-test report

- **One prompt change:** Added explicit instruction to produce original captions and not copy existing captions word-for-word, while matching only broad style patterns.
- **Baseline output captured?** Not yet.
- **Re-test performed?** No — pending local execution.
- **Did it help?** Unknown until baseline and updated outputs are compared. Record the evidence and conclusion here after testing.
