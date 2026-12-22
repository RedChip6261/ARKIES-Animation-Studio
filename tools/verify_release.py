"""Verify the distributed files before local edits or regenerated evidence."""
from pathlib import Path
import hashlib
p=Path(__file__).resolve().parents[1]
count=0
for line in (p/'SHA256SUMS').read_text().splitlines():
    expected,rel=line.split('  ',1)
    if hashlib.sha256((p/rel).read_bytes()).hexdigest()!=expected:raise ValueError('Modified '+rel)
    count+=1
print('Verified',count,'release files')
