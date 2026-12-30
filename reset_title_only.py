from src import tracker

wb = tracker.load_tracker()
ws = wb["Jobs"]
col = {name: i for i, name in enumerate(tracker.COLUMNS)}

cleared = 0
for row in ws.iter_rows(min_row=2, values_only=False):
    if row[col["Description"]].value == "Title only":
        row[col["Relevance"]].value = None
        row[col["Why"]].value = None
        row[col["CV used"]].value = None
        cleared += 1

tracker.save(wb)
print(f"Cleared {cleared} title-only rows for re-scoring.")