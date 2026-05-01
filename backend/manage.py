#!/usr/bin/env python3
"""CLI management script for FaceRoll."""
import argparse
import sys

from app.auth import create_user
from app.config import settings
from app.database import get_db, init_db


def cmd_create_admin(args):
    init_db(settings.DATABASE_PATH)
    db = get_db(settings.DATABASE_PATH)
    try:
        user_id = create_user(
            db,
            email=args.email,
            password=args.password,
            name=args.name,
            role="admin",
        )
        print(f"Admin user created: id={user_id}, email={args.email}")
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description="FaceRoll management CLI")
    subparsers = parser.add_subparsers(dest="command")

    # create-admin
    admin_parser = subparsers.add_parser("create-admin", help="Create an admin user")
    admin_parser.add_argument("--email", required=True, help="Admin email address")
    admin_parser.add_argument("--password", required=True, help="Admin password")
    admin_parser.add_argument("--name", default="Admin", help="Admin display name")

    args = parser.parse_args()

    if args.command == "create-admin":
        cmd_create_admin(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
