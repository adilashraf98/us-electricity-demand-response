import csv
import hashlib
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

EIA = "https://www.eia.gov/electricity/data/eia861/"
ZENODO = "https://zenodo.org/records/20380552/files/"
YEARS = range(2013, 2026)
ROOT = Path(__file__).resolve().parents[1]


def archives(folder, offline):
    folder.mkdir(parents=True, exist_ok=True)
    with (ROOT / "config/sources.csv").open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    if [int(record["year"]) for record in records] != list(YEARS):
        raise ValueError("Archive manifest must contain each configured year exactly once")
    for record in records:
        year = int(record["year"])
        path = folder / f"f861{year}.zip"
        if not path.exists():
            if offline:
                raise FileNotFoundError(path)
            with urlopen(record["url"], timeout=90) as response:
                content = response.read()
            if hashlib.sha256(content).hexdigest() != record["sha256"]:
                raise ValueError(f"{year} download differs from the research vintage")
            temporary = path.with_suffix(".part")
            temporary.write_bytes(content)
            temporary.replace(path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError(f"{path} differs from the research vintage")
        with ZipFile(path) as archive:
            damaged = archive.testzip()
            if damaged:
                raise ValueError(f"Corrupt archive member: {damaged}")
        yield year, path
