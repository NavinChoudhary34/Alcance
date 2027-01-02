import csv
import hashlib
import os
import tomllib

import pytest

from alcance.config import PROJECT_ROOT


def test_data_catalog():
    catalog_path = PROJECT_ROOT / "configs/data_catalog.toml"

    with catalog_path.open("rb") as file:
        datasets = tomllib.load(file)["dataset"]

    ids = [dataset["id"] for dataset in datasets]

    assert len(ids) == len(set(ids)), "Duplicate dataset IDs"

    for dataset in datasets:
        assert dataset["path"], f"Missing path: {dataset['id']}"
        assert dataset["source_url"].startswith("https://")
        assert dataset["publisher"]
        assert dataset["reference_period"]


def test_data_checksums():
    manifest_path = PROJECT_ROOT / "configs/data_checksums.csv"

    with manifest_path.open(encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))

    assert records, "Checksum manifest is empty"

    if os.getenv("CI") == "true" and not any(
        (PROJECT_ROOT / record["path"]).exists() for record in records
    ):
        pytest.skip("DVC datasets are not available in CI")

    for record in records:
        path = PROJECT_ROOT / record["path"]

        assert path.is_file(), f"Missing file: {path}"

        with path.open("rb") as file:
            checksum = hashlib.file_digest(file, "sha256").hexdigest()

        assert checksum == record["sha256"], f"Checksum mismatch: {path}"
