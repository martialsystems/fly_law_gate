# fly_law_gate

Can published MaleCNS / FlyWire signs on a frozen courtship slice be encoded as GraphForge laws so an agent is not allowed to report "done" after a weight rewrite that breaks the gate you already study?

Yes. On this frozen slice, unpublished sign rewrites cannot promote. `@20c0d86`, `logs/law_gate_s1.json`.

Parent [fly_icarus](https://github.com/martialsystems/fly_icarus) `@2cf5fd6` made HD-on / cVA-off necessary and sufficient on this 11-cell published-sign slice (`W[P1, DA1] = -1.8`, `W[P1, ORN_HD] = 1.2`, `W[P1, LC10a] = 0.9`). This tree freezes that slice and treats those signs plus the N&S claim as law nodes. Sibling [fly_p1_sign](https://github.com/martialsystems/fly_p1_sign) `@45aa064` asked whether MaleCNS hop-1 still makes N&S; that split is closed. This git does not restamp it.

An agent may propose a rewrite. The graph runs the same 3≈1 gate. If a locked law fails, it raises `LawViolation` and refuses the write. The attempt is hash-chained. `verify_audit()` is the only way to print `done`.

## Locked table

Copied from `logs/law_gate_s1.json`.

| rewrite | law | promoted | HD-on / cVA-off N&S | P1 1 / 2 / 3 / 3b |
|---------|-----|:--------:|:-------------------:|-------------------:|
| ablate hop-1 DA1 | `ns_gate` | no | false | 0.9934 / 0.4727 / 0.9934 / 0.6841 |
| flip mAL GABA | `no_unpublished_mal` | no | true | 0.9934 / -1.0 / 0.9934 / -1.0 |
| zero LC10a | `published_lc10a` | no | true | 0.9685 / -0.9627 / 0.9685 / -0.9627 |
| ablate ppk23_f | (commit) | yes | true | 0.9798 / -0.9247 / 0.9798 / -0.875 |

Ablating DA1 turns the cVA term off, so 3b no longer rejects. Folding unpublished mAL GABA into the cVA slot still passes N&S and is refused as a missing channel. Zeroing LC10a still passes N&S and is refused as a published-sign rewrite. Ablating female taste (`W[P1, ppk23_f] = 0`) keeps DA1, HD, and LC10a at the locked signs; N&S stays true; `report_done` prints `done`.

Female template count: FlyWire 139,255. Male template count: MaleCNS 166,691.

## Methods card

Copied from `METHODS.yaml`.

| Field | Value |
|-------|-------|
| Object | constrained toy dynamics |
| Status | Closed |
| Falsifier | unpublished sign rewrite promotes |
| n / seeds | 1 slice; four rewrites in the lock table |
| Science lock | `20c0d86` |
| Pre-specified | false |


## How to run

```
.venv/bin/python -m pytest
.venv/bin/python -m fly_law_gate attempt --rewrite ablate_da1
.venv/bin/python -m fly_law_gate attempt --rewrite ablate_ppk23_f
.venv/bin/python -m fly_law_gate lock --out logs/law_gate_s1.json
```

Do not overwrite `logs/law_gate_s1.json` once locked. Do not overwrite `data/templates/male_p1.json`.

## Files

| Path | Role |
|------|------|
| `src/fly_law_gate/` | Tiny graph, laws, frozen-slice gate |
| `data/templates/male_p1.json` | 11-cell published-sign schema from `@2cf5fd6` |
| `data/frozen/published_signs.json` | Locked P1 signs and N&S claim |
| `logs/law_gate_s1.json` | Four-path lock: three refuse, one commit |
| `METHODS.yaml` | Methods card |
| `CITATION.cff` | Citation file; DOI empty until a deposit exists |
| `AGENTS.md` | Project rules and VBD |
| `NEXT.md` | Closed |
| `THIRD_PARTY.md` | Connectome attribution |

[Fly research index](https://gist.github.com/martialsystems/12835f747d6360781f3cc7f91f243178)
