# Agent notes: fly_law_gate

MITNC-1.0 for original code. FlyWire and MaleCNS remain under their published licenses (typically CC BY 4.0).

Question: Can published MaleCNS / FlyWire signs on a frozen courtship slice be encoded as GraphForge laws so an agent is not allowed to report "done" after a weight rewrite that breaks the gate you already study?

This tree is a tiny Python engine. It does not pin commercial GraphForge. The frozen slice is the 11-cell published-sign schema from [fly_icarus](https://github.com/martialsystems/fly_icarus) `@2cf5fd6`. Do not restamp that battery. Do not unfreeze. Do not fold a new hop-1 W.

Laws after `run_gate`: no unpublished mAL channel, HD-on / cVA-off N&S, published `W[P1, DA1] = -1.8`, `W[P1, LC10a] = 0.9`, `W[P1, ORN_HD] = 1.2`. `report_done` is the only done printer and it calls `verify_audit` first.

Verify-before-done is the finish gate. GraphForge success note lives in the private engine docs, not as a pin here.

## Verify

`python3 ~/agent_laws_verify_before_done/vbd_gate.py check --app-root . --claim-done`

Do not use stock `/usr/bin/python3 -m pytest`.
