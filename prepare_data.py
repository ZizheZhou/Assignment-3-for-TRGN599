"""Fetch only the original Zenodo files needed for pretrained Figure 4 inference."""
import concurrent.futures
import json
from pathlib import Path
import struct
import subprocess
import zlib
import hashlib

BASE = Path(__file__).resolve().parent
DEST = BASE / "vendor"
CACHE = BASE / ".downloads"
URL = "https://zenodo.org/records/4776448/files/data.zip?download=1"
ZIP_SIZE = 2317398271
FILES = [
    "data/tcga_gdsc_drug_mapping.csv",
    "data/tcga/tcga_drug_first_treatment.csv",
    "data/tcga/tcga_drug_first_response.csv",
    "data/preprocessed_dat/uq1000_feature.csv",
    "data/preprocessed_dat/gem_non_gex.csv",
    "data/preprocessed_dat/gem_res_gex.csv",
    "data/preprocessed_dat/fu_non_gex.csv",
    "data/preprocessed_dat/fu_res_gex.csv",
]


def fetch(start, end, path):
    expected = end - start + 1
    if path.exists() and path.stat().st_size == expected:
        return path.read_bytes()
    subprocess.run([
        "curl", "-sS", "-L", "--fail", "--retry", "3", "--max-time", "240",
        "--max-filesize", str(expected), "-r", f"{start}-{end}", URL,
        "-o", str(path),
    ], check=True)
    data = path.read_bytes()
    if len(data) != expected:
        raise RuntimeError(f"Unexpected byte-range length: {path}")
    return data


def main():
    CACHE.mkdir(exist_ok=True)
    tail = fetch(ZIP_SIZE - 65536, ZIP_SIZE - 1, CACHE / "zip_tail.bin")
    eocd = struct.unpack_from("<4s4H2LH", tail, tail.rfind(b"PK\x05\x06"))
    directory = fetch(eocd[6], eocd[6] + eocd[5] - 1, CACHE / "zip_directory.bin")
    entries = {}
    pos = 0
    while directory[pos:pos+4] == b"PK\x01\x02":
        header = struct.unpack_from("<4s6H3L5H2L", directory, pos)
        n, e, c = header[10:13]
        name = directory[pos+46:pos+46+n].decode()
        entries[name] = header
        pos += 46+n+e+c

    def extract(name):
        header = entries[name]
        offset, compressed_size = header[-1], header[8]
        local = fetch(offset, offset+29, CACHE / (Path(name).name + ".header"))
        fields = struct.unpack("<4s5H3L2H", local)
        start = offset + 30 + fields[-2] + fields[-1]
        compressed = fetch(start, start+compressed_size-1, CACHE / (Path(name).name + ".deflate"))
        raw = zlib.decompress(compressed, -15) if header[4] == 8 else compressed
        if len(raw) != header[9] or zlib.crc32(raw) & 0xffffffff != header[7]:
            raise RuntimeError(f"ZIP CRC/size verification failed: {name}")
        target = DEST / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        print(f"Verified {name} ({len(raw):,} bytes)", flush=True)
        return {"file": name, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        manifest = list(pool.map(extract, FILES))
    (DEST / "data_manifest.json").write_text(json.dumps({"source": URL, "files": manifest}, indent=2)+"\n")


if __name__ == "__main__":
    main()
