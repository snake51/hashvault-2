import argparse

from hashvault import HashVault


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hashvault", description="Store SHA-256 hashes in a local vault."
    )
    parser.add_argument("--db", default="hashes.db", help="SQLite database path")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_text_parser = subparsers.add_parser("add-text", help="Hash and store text")
    add_text_parser.add_argument("text")
    add_text_parser.add_argument("--label")

    add_file_parser = subparsers.add_parser("add-file", help="Hash and store a file")
    add_file_parser.add_argument("path")
    add_file_parser.add_argument("--label")

    subparsers.add_parser("list", help="List stored hashes")

    export_parser = subparsers.add_parser("export", help="Export stored hashes")
    export_parser.add_argument("--format", choices=("json", "csv"), required=True)
    export_parser.add_argument("--out", required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    vault = HashVault(args.db)

    if args.command == "add-text":
        record = vault.add_text(args.text, args.label)
        print(f"{record.id}: {record.label} [{record.source_type}] {record.sha256}")
    elif args.command == "add-file":
        record = vault.add_file(args.path, args.label)
        print(f"{record.id}: {record.label} [{record.source_type}] {record.sha256}")
    elif args.command == "list":
        for record in vault.list_records():
            print(
                f"{record.id}: {record.label} [{record.source_type}] "
                f"{record.sha256} ({record.created_at})"
            )
    elif args.command == "export":
        output = (
            vault.export_json(args.out)
            if args.format == "json"
            else vault.export_csv(args.out)
        )
        print(output)


if __name__ == "__main__":
    main()
