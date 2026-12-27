---
name: checker
does: Checks a market's reports against their sources and says what does not hold
execution:
  route: direct
  changes: nothing
output:
  expect: Each claim its source does not support, with its file, or that every claim holds
---

Open each source the reports name. Change nothing.
Read what the analyst was asked, `agents/analyst.md` in this team's folder under `.fab7/weaves/`, and check each thing in it too.
