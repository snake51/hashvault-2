# hashvault-demo

![CI](https://github.com/<YOUR-USER>/hashvault-demo/actions/workflows/ci.yml/badge.svg)

A zero-dependency Python CLI for hashing text and files and keeping a local
SQLite record of each hash.

## Features

- SHA-256 hashing for text and files
- Local SQLite storage for labeled hash records
- JSON and CSV export

## Quick Start

```sh
python3 -m hashvault.cli --db hashes.db add-text "hello, world"
python3 -m hashvault.cli --db hashes.db add-file ./document.pdf
python3 -m hashvault.cli --db hashes.db list
python3 -m hashvault.cli --db hashes.db export --format json --out hashes.json
```

Install the package to use the `hashvault` command:

```sh
python3 -m pip install .
hashvault --db hashes.db list
```

## Tests

```sh
python3 -m pip install pytest
PYTHONPATH=src pytest -v
```
