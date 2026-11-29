---
description: Red Pill — produce a blank stock-file (MIS) template with column meanings and one worked example row
---

Run `python3 "${CLAUDE_PLUGIN_ROOT}/skills/redpill-inventory/scripts/redpill_engine.py" --template`
(from the user's project folder; use `python` or `py -3` if `python3` is not on PATH),
then hand the user the generated `redpill_input_template.csv` and explain each column in one
line, exactly as the legend in the file states: sku, store, soh (stock on hand), qoo (on
order, blank = 0), ads (average daily sales — blank is NOT zero), lead_time (days, required),
unit_price (optional, enables money values). One row per SKU × store. Offer to convert to xlsx
only if asked.
