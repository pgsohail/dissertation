from __future__ import annotations

import os
import pathlib
import requests


def _download(url: str, dest: str) -> None:
    dest_path = pathlib.Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    if dest_path.exists() and dest_path.stat().st_size > 0:
        return

    r = requests.get(url, stream=True, timeout=60)
    r.raise_for_status()
    with open(dest, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            if chunk:
                f.write(chunk)


def download_public_data(data_dir: str) -> dict:
    """
    Best-effort downloader.
    NHS sources can move; this stores raw files if reachable.
    If downloads fail, the pipeline later falls back to a built-in demo dataset.
    """
    results = {"downloaded": [], "failed": []}
    # These URLs may change; kept as best-effort references.
    targets = [
        # NHS Digital hospital outpatient activity publication landing page (may not be direct CSV)
        ("https://digital.nhs.uk/data-and-information/publications/statistical/hospital-outpatient-activity", "hoa_landing.html"),
        ("https://www.gov.uk/government/statistics/english-indices-of-deprivation-2019", "imd2019_landing.html"),
        ("https://www.gp-patient.co.uk/", "gp_patient_survey_landing.html"),
        ("https://www.england.nhs.uk/statistics/statistical-work-areas/rtt-waiting-times/", "rtt_landing.html"),
    ]

    for url, name in targets:
        dest = os.path.join(data_dir, "raw", name)
        try:
            _download(url, dest)
            results["downloaded"].append({"url": url, "path": dest})
        except Exception as e:
            results["failed"].append({"url": url, "error": str(e)})

    return results

