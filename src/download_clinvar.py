"""Download two archived ClinVar variant_summary releases and record checksums."""
import argparse
import hashlib
import shutil
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://ftp.ncbi.nlm.nih.gov/pub/clinvar/tab_delimited/archive"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def candidate_urls(month):
    name = f"variant_summary_{month}.txt.gz"
    # Older releases may sit in a per-year folder, so try both layouts.
    return [f"{BASE}/{name}", f"{BASE}/{month[:4]}/{name}"]


def download(month):
    dest = RAW / f"variant_summary_{month}.txt.gz"
    if dest.exists():
        print(f"Already have {dest.name}")
        return dest
    part = dest.with_name(dest.name + ".part")
    for url in candidate_urls(month):
        try:
            print(f"Trying {url}")
            with urllib.request.urlopen(url, timeout=120) as resp, open(part, "wb") as out:
                expected = resp.headers.get("Content-Length")
                shutil.copyfileobj(resp, out)
        except urllib.error.HTTPError as err:
            if err.code == 404:
                continue
            raise
        if expected and part.stat().st_size != int(expected):
            raise SystemExit("Incomplete download. Run the script again.")
        part.rename(dest)
        return dest
    raise SystemExit(f"No archive found for {month}. Check {BASE} in a browser.")


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", default="2021-01", help="YYYY-MM")
    parser.add_argument("--followup", default="2026-11", help="YYYY-MM")
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    lines = [f"{sha256(p)}  {p.name}" for p in map(download, (args.baseline, args.followup))]
    (RAW.parent / "checksums.sha256").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
