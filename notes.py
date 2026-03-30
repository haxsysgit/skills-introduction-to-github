#!/usr/bin/env python3
"""Simple command-line note-taking application."""

import argparse
import json
import os
import sys
from datetime import datetime

NOTES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes.json")


def load_notes():
    """Load notes from the JSON file."""
    if not os.path.exists(NOTES_FILE):
        return []
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as exc:
            print(f"Error: notes file is corrupted and could not be read ({exc}).")
            print(f"Please fix or remove '{NOTES_FILE}' and try again.")
            sys.exit(1)


def save_notes(notes):
    """Save notes to the JSON file."""
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2, ensure_ascii=False)


def add_note(title, content):
    """Add a new note."""
    notes = load_notes()
    note = {
        "id": (max((n["id"] for n in notes), default=0) + 1),
        "title": title,
        "content": content,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    notes.append(note)
    save_notes(notes)
    print(f"Note #{note['id']} added: {title!r}")


def list_notes():
    """List all notes."""
    notes = load_notes()
    if not notes:
        print("No notes yet. Use 'add' to create one.")
        return
    for note in notes:
        print(f"[{note['id']}] {note['title']}  ({note['created_at']})")
        print(f"    {note['content']}")
        print()


def delete_note(note_id):
    """Delete a note by ID. Raises KeyError if the note is not found."""
    notes = load_notes()
    remaining = [n for n in notes if n["id"] != note_id]
    if len(remaining) == len(notes):
        raise KeyError(note_id)
    save_notes(remaining)
    print(f"Note #{note_id} deleted.")


def search_notes(query):
    """Search notes by title or content (case-insensitive)."""
    notes = load_notes()
    query_lower = query.lower()
    results = [
        n
        for n in notes
        if query_lower in n["title"].lower() or query_lower in n["content"].lower()
    ]
    if not results:
        print(f"No notes match '{query}'.")
        return
    for note in results:
        print(f"[{note['id']}] {note['title']}  ({note['created_at']})")
        print(f"    {note['content']}")
        print()


def build_parser():
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        description="Simple Python note-taking app",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python notes.py add "Shopping list" "Milk, eggs, bread"
  python notes.py list
  python notes.py search "milk"
  python notes.py delete 1
""",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")
    subparsers.required = True

    # add
    add_parser = subparsers.add_parser("add", help="Add a new note")
    add_parser.add_argument("title", help="Note title")
    add_parser.add_argument("content", help="Note content")

    # list
    subparsers.add_parser("list", help="List all notes")

    # delete
    delete_parser = subparsers.add_parser("delete", help="Delete a note by ID")
    delete_parser.add_argument("id", type=int, metavar="ID", help="Note ID")

    # search
    search_parser = subparsers.add_parser("search", help="Search notes")
    search_parser.add_argument("query", help="Search term")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "add":
        add_note(args.title, args.content)
    elif args.command == "list":
        list_notes()
    elif args.command == "delete":
        try:
            delete_note(args.id)
        except KeyError:
            print(f"No note found with ID {args.id}.")
            sys.exit(1)
    elif args.command == "search":
        search_notes(args.query)


if __name__ == "__main__":
    main()
