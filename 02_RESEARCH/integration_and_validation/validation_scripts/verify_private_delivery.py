"""Verify the original private delivery without extracting or modifying it."""
import argparse, hashlib, zipfile, sys
from pathlib import Path
EXPECTED = "6c07f4b213d68c6f9a8c84d1800faf2b2d93146f23dd79c7941bd32f7c9660cf"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    a=p.parse_args()
    h=hashlib.sha256()
    with a.archive.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024), b""):
            h.update(block)
    match=h.hexdigest()==EXPECTED
    print("SHA256:",h.hexdigest())
    print("EXPECTED HASH:", "PASS" if match else "FAIL")
    try:
        with zipfile.ZipFile(a.archive) as z:
            bad=z.testzip()
            print("ZIP CRC:", "PASS" if bad is None else "FAIL")
            print("FILES:",sum(not i.is_dir() for i in z.infolist()))
    except (zipfile.BadZipFile, OSError) as e:
        print("ZIP CRC: FAIL",e)
        return 1
    return 0 if match and bad is None else 1
if __name__=="__main__":
    sys.exit(main())
