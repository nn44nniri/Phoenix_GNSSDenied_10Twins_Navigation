#!/usr/bin/env python3
"""Download complete official EMAG2 rasters with verified HTTP byte ranges.

This changes transport only: the canonical builder validates and consumes the
same complete NOAA TIFF files. Unsupported range servers use the existing
canonical single-stream downloader instead. No model data is synthesized.
"""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
import time

import requests


def download(url, destination, *, workers=4):
    destination = Path(destination)
    with requests.head(url, allow_redirects=True, timeout=30) as response:
        response.raise_for_status()
        length = int(response.headers.get("Content-Length", "0"))
        etag = response.headers.get("ETag")
        ranges = response.headers.get("Accept-Ranges", "").lower() == "bytes"
    if destination.is_file() and destination.stat().st_size == length and length:
        return {"status": "EXISTING", "path": str(destination), "bytes": length, "url": url}
    if not ranges or length <= 0:
        return {"status": "CANONICAL_FALLBACK", "reason": "No verified range support", "url": url}
    destination.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=".ranges-", dir=destination.parent) as directory:
        directory = Path(directory)
        # Small ranges avoid one slow long-lived connection delaying an entire
        # global raster. Concurrency remains capped at four requests.
        size = min((length + workers - 1) // workers, 4 * 1024 * 1024)
        pieces = [(i, first, min(length - 1, first + size - 1))
                  for i, first in enumerate(range(0, length, size))]
        def fetch(piece):
            index, first, last = piece
            headers = {"Range": f"bytes={first}-{last}", "Accept-Encoding": "identity"}
            if etag:
                headers["If-Match"] = etag
            path = directory / str(index)
            with requests.get(url, headers=headers, stream=True, timeout=(30, 180)) as response:
                expected = f"bytes {first}-{last}/{length}"
                if response.status_code != 206 or response.headers.get("Content-Range") != expected:
                    raise RuntimeError(f"Unverified HTTP range: {response.status_code}, {response.headers.get('Content-Range')}")
                with path.open("wb") as handle:
                    for block in response.iter_content(1024 * 1024):
                        if block:
                            handle.write(block)
            if path.stat().st_size != last - first + 1:
                raise RuntimeError("Incomplete byte range")
            print(f"NOAA range {index + 1}/{len(pieces)} complete: {path.stat().st_size} bytes", flush=True)
            return path
        with ThreadPoolExecutor(max_workers=workers) as pool:
            paths = list(pool.map(fetch, pieces))
        staging = directory / "complete.tif"
        digest = hashlib.sha256()
        with staging.open("wb") as handle:
            for path in paths:
                with path.open("rb") as part:
                    for block in iter(lambda: part.read(1024 * 1024), b""):
                        digest.update(block)
                        handle.write(block)
        if staging.stat().st_size != length:
            raise RuntimeError("Assembled length differs from the official server length")
        os.replace(staging, destination)
    return {"status": "DOWNLOADED", "url": url, "path": str(destination), "bytes": length,
            "sha256": digest.hexdigest(), "seconds": round(time.monotonic() - started, 3), "verified_ranges": len(pieces)}


def main():
    root = Path(__file__).resolve().parents[1]
    target = root / "internet_datasets/boulder_multilayer_map_builder/magnetic"
    base = "https://www.ngdc.noaa.gov/geomag/data/EMAG2/"
    rows = []
    for filename in ("EMAG2_V3_UpCont_DataTiff.tif", "EMAG2_V3_Error_DataTiff.tif", "EMAG2_V3_Code.tif"):
        print("Prefetch complete official NOAA source:", filename, flush=True)
        try:
            row = download(base + filename, target / filename)
        except (requests.RequestException, RuntimeError) as error:
            row = {"status": "CANONICAL_FALLBACK", "url": base + filename, "reason": str(error)}
        rows.append(row)
        print(json.dumps(row), flush=True)
    target.mkdir(parents=True, exist_ok=True)
    (target / "TRANSPORT_REPORT.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
