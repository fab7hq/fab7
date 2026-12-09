// Every end of a turn, to the signal script, whatever ended it: the person's interrupt
// sends no classic hook, so without this a pane would read as still working. Its final
// text goes with it: Stop's field can hold an earlier one, and the transcript lags.
import type { Register } from 'claude-code';

export const register: Register = (on) => {
  on('turn.complete', async ($, e, next) => {
    const ended = await next(e);
    // A subagent's turn is not the pane's.
    if (e.agentId === undefined) {
      const said = JSON.stringify({
        session_id: await $.session.id(),
        cwd: await $.session.cwd(),
        reason: e.reason,
        answer: e.answer,
      });
      const signal = [`${$.plugin.root}/hooks/weft-signal`, 'claude-code', 'TurnComplete'];
      void $.process.run(signal, { stdin: said, timeoutMs: 10_000 }).catch(() => undefined);
    }
    return ended;
  });
};
