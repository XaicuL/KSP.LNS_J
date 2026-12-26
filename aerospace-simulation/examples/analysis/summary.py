"""Print a small summary of a telemetry.csv file."""
import csv
import sys
from pathlib import Path

path = Path(sys.argv[1])
with path.open(newline='', encoding='utf-8') as stream:
    rows = list(csv.DictReader(stream))
if not rows:
    raise SystemExit('No telemetry samples')
for column in ('ut_s', 'altitude_m', 'mass_kg', 'sample_duration_s'):
    values = [float(row[column]) for row in rows]
    print(f'{column}: min={min(values):.6g} max={max(values):.6g}')
print(f'samples: {len(rows)}')
