import sys
from .verify import verify_release
ok, problems = verify_release(sys.argv[1])
print("PASS" if ok else "FAIL")
for p in problems:
    print(" -", p)
sys.exit(0 if ok else 1)
