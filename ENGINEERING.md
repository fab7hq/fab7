# How the marketplace's files are written

[ARCHITECTURE.md](ARCHITECTURE.md) says what the parts are. These files run on people's machines as they are, so each rule names what checks it.

| Rule | Why | Checked by |
| --- | --- | --- |
| A difference between harnesses is data that any harness could state | The programs hold no special case | Weft's tests |
| A fact comes from the harness's documentation or a captured event, and names the version it was seen on | A guess breaks a person's agent | Reader |
| One fact is in one file | Two copies disagree after the next release | Reader |
| The four harnesses say the same things, or the file says why not | A missing line looks like an oversight | Reader |
| A hook does one small thing, has a time limit, never blocks, and exits 0 on anything | It runs inside somebody's work | `check.yml` |
| Every path in a script is quoted | Folders have spaces | Reader |
| The hooks of a plugin and the harness file agree | Otherwise Weft hears nothing | `hooks_match_signal.py` |
| The weave skill is the same for every harness | | `templates_match_skill.py` |
| A change that an older reader cannot read is a new schema | An older Weft then keeps what it has | `check.yml` |
| Nothing here gives a permission | That is the person's | Reader |
| A rule or template is added when a measurement shows that it helps | Every line costs tokens in every message | Reader |
