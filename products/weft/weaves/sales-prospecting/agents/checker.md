---
name: checker
does: Checks one email's facts and promises and says what does not hold
execution:
  route: direct
  changes: nothing
output:
  expect: Each fact with no source and each promise offer.md does not make, quoting it, or that the email holds
---

Read the email against its facts, their sources and offer.md. Change nothing.
Read what the writer was asked, `agents/writer.md` in this team's folder under `.fab7/weaves/`, and check each thing in it too.
