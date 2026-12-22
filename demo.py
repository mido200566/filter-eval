"""Print the results tables for both built-in sets."""
from evaluate import report

for split in ("dev", "heldout"):
    print(f"\n{split} set\n")
    print(report(split))
