import csv
import hashlib
import json

from hashvault import HashVault


def test_hashing_records_and_exports(tmp_path):
    vault = HashVault(tmp_path / "hashes.db")
    text = "hello, hashvault"
    source_file = tmp_path / "sample.txt"
    source_file.write_text("file contents", encoding="utf-8")

    text_record = vault.add_text(text)
    file_record = vault.add_file(source_file)

    assert vault.hash_text(text) == hashlib.sha256(text.encode()).hexdigest()
    assert vault.hash_file(source_file, chunk_size=3) == hashlib.sha256(
        b"file contents"
    ).hexdigest()
    assert text_record.sha256 == hashlib.sha256(text.encode()).hexdigest()
    assert file_record.sha256 == hashlib.sha256(b"file contents").hexdigest()
    assert [record.id for record in vault.list_records()] == [
        file_record.id,
        text_record.id,
    ]
    assert text_record.label == text
    assert file_record.label == source_file.name

    json_path = vault.export_json(tmp_path / "hashes.json")
    csv_path = vault.export_csv(tmp_path / "hashes.csv")
    json_records = json.loads(json_path.read_text(encoding="utf-8"))
    with csv_path.open(encoding="utf-8", newline="") as file:
        csv_records = list(csv.DictReader(file))

    assert [record["sha256"] for record in json_records] == [
        file_record.sha256,
        text_record.sha256,
    ]
    assert [record["sha256"] for record in csv_records] == [
        file_record.sha256,
        text_record.sha256,
    ]
    assert list(csv_records[0]) == [
        "id",
        "label",
        "source_type",
        "sha256",
        "created_at",
    ]
