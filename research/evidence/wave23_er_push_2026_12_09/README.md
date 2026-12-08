# Wave23 E_R push evidence (AC-116)

**RESEARCH_ONLY.** `ENABLE=false`. Production Portfolio MDD **8%** unchanged.

## What lives here

| File | Role |
|---|---|
| `wave23_er_push_calibration.json` | Geometry + MC E_R lever map + optional handoff fold-in |
| `wave23_er_push_summary.json` | Headline |
| `wave23_er_push_index.json` | Pointers + sha |
| `wave23_sixth_line_handoff.schema.json` | Contract for local worker |
| `wave23_sixth_line_handoff.json` | **Local worker drops real WF here** (absent until then) |

## Local worker handoff

On `C:\workspace\a6cow`, after coarse WF (cost×1.5, IS≥100, IS∧OOS E_R>0):

1. Write `wave23_sixth_line_handoff.json` matching the schema (real numbers only).
2. Re-run:

```powershell
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
# After syncing this branch's lib/a6research into the live tree:
python C:\workspace\a6cow\lib\a6research\scripts\run_wave23_er_push_v1.py
```

Or from this git checkout:

```bash
PYTHONPATH=lib python3 lib/a6research/scripts/run_wave23_er_push_v1.py
```

## Honesty

- No fabricated sixth-line WF numbers in the scaffold commit.
- `er_mult>1` MC rows are **hypothetical** durable-E_R levers until handoff proves them.
- Success claim only when handoff has ≥1 passer and calibration folds it in.
