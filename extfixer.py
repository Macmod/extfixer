#!/usr/bin/env python3
import os
from datetime import datetime
import mimetypes
import tempfile
import subprocess
import argparse
import logging
import shutil
import json
import sys


EXTRA_MIME_MAP = {
    "text/x-script.python": ".py",
    "text/x-shellscript": ".sh",
    "application/x-dosexec": ".exe",
    "application/x-sharedlib": ".so",
    "text/x-php": ".php",
    "text/x-msdos-batch": ".bat",
    "text/x-c": ".c",
    "text/x-c++": ".cpp",
    "application/x-rar": ".rar",
    "application/x-rpm": ".rpm",
    "audio/x-m4a": ".m4a"
}


def detect_mime(path):
    """Detect MIME type of a file using the `file` command."""
    try:
        mime = subprocess.check_output(
            ['file', '--mime-type', '-b', path],
            stderr=subprocess.DEVNULL
        ).decode().strip()
        return mime
    except (subprocess.CalledProcessError, FileNotFoundError):
        logging.error('`file` command not found. Please install it (e.g. `apt install file`).')
        sys.exit(1)


def get_extensions(mime):
    """Guess extension from MIME type."""
    if mime in EXTRA_MIME_MAP:
        return [EXTRA_MIME_MAP[mime]]
    exts = mimetypes.guess_all_extensions(mime)
    return exts


def detect_and_rename(directory, recursive=False, dry_run=False, force=False,
                      ignore_ext=None, ignore_mime=None, replace_ext=False,
                      log_file=None):
    ignore_ext = set(ext.lower() for ext in (ignore_ext or []))
    ignore_mime = set(ignore_mime or [])

    renames = []

    """Detect and rename files in a directory."""
    for root, dirs, files in os.walk(directory):
        for fname in files:
            # Skip if file has an ignored extension
            if any(fname.lower().endswith(e) for e in ignore_ext):
                logging.warning(f"Skipping '{fname}': ignored extension found.")
                continue

            path = os.path.join(root, fname)
            mime = detect_mime(path)

            # Skip ignored MIME types
            if mime in ignore_mime:
                logging.warning(f"Skipping '{fname}': ignored MIME type '{mime}'.")
                continue

            exts = get_extensions(mime)

            if len(exts) == 0:
                logging.warning(f"Skipping '{fname}': unknown MIME type '{mime}'.")
                continue
            else:
                ext = exts[0]

            if any(fname.endswith(e) for e in exts):
                logging.warning(f"Skipping '{fname}': already correct for MIME type '{mime}'.")
                continue

            if replace_ext:
                base = os.path.splitext(path)[0]  # drop old extension
            else:
                base = path
            new_name = base + ext

            if os.path.exists(new_name):
                if force:
                    logging.warning(f"Overwriting existing file: {new_name}")
                    if not dry_run:
                        os.remove(new_name)
                else:
                    logging.error(f"File exists, skipping: {new_name}")
                    continue

            logging.info(f"Renaming {fname} -> {os.path.basename(new_name)}")
            if not dry_run:
                renames.append({"old": path, "new": new_name})
                shutil.move(path, new_name)

        if not recursive:
            break

    # Save log if requested
    if log_file and renames:
        try:
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(renames, f, indent=2)
            logging.info(f'Logfile saved to "{log_file}" (if you need --undo the changes).')
        except Exception as e:
            logging.error(f"Could not save log: {e}")

    return len(renames)


def undo_from_log(log_file, dry_run=False, force=False):
    """Undo renames listed in a log file."""
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            renames = json.load(f)
    except Exception as e:
        logging.error(f"Failed to read log file {log_file}: {e}")
        sys.exit(1)

    # Reverse order to avoid collisions
    for entry in reversed(renames):
        old, new = entry["old"], entry["new"]
        if not os.path.exists(new):
            logging.warning(f"Cannot undo {new} -> {old}: file missing")
            continue
        if os.path.exists(old):
            if force:
                logging.warning(f"Overwriting existing file: {old}")
                if not dry_run:
                    os.remove(old)
            else:
                logging.error(f"File exists, skipping undo: {old}")
                continue
        logging.info(f"Undoing {new} -> {old}")
        if not dry_run:
            shutil.move(new, old)

# ANSI color codes
RESET = "\033[0m"
RED = "\033[91m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
BLUE = "\033[94m"
CYAN = "\033[96m"

class EmojiFormatter(logging.Formatter):
    EMOJIS = {
        logging.DEBUG: "🐛",
        logging.INFO: "ℹ️",
        logging.WARNING: "🟡",
        logging.ERROR: "❌",
        logging.CRITICAL: "💥",
    }

    COLORS = {
        logging.DEBUG: CYAN,
        logging.INFO: BLUE,
        logging.WARNING: YELLOW,
        logging.ERROR: YELLOW,
        logging.CRITICAL: RED,
    }

    def format(self, record):
        color = self.COLORS.get(record.levelno, RESET)
        emoji = self.EMOJIS.get(record.levelno, "")
        record.msg = f"{color}{emoji} {record.msg}{RESET}"
        return super().format(record)

def setup_logging(verbosity: int):
    """Setup logging with colors and emojis based on verbosity."""
    if verbosity <= 0:
        level = logging.INFO
    else:
        level = logging.DEBUG

    handler = logging.StreamHandler()
    handler.setFormatter(EmojiFormatter("%(message)s"))
    logging.basicConfig(level=level, handlers=[handler])


def main():
    print(f'{GREEN}.~. eXtFiXeR .~.{RESET}')

    parser = argparse.ArgumentParser(
        description='A simple utility to fix incorrect/missing extensions across multiple files.'
    )
    parser.add_argument(
        'directory', nargs='?', default='.',
        help='Target directory (default: current directory)'
    )
    parser.add_argument(
        '-r', '--recursive', action='store_true',
        help='Recursively scan subdirectories'
    )
    parser.add_argument(
        '-n', '--dry-run', action='store_true',
        help='Preview changes without renaming'
    )
    parser.add_argument(
        '-f', '--force', action='store_true',
        help='Force overwrite if target filename exists'
    )
    parser.add_argument(
        '-v', '--verbose', action='count', default=0,
        help='Increase output verbosity (-v for debug)'
    )
    parser.add_argument(
        '--ignore-ext', nargs='+', metavar='EXT',
        help='List of extensions to ignore (e.g. --ignore-ext .txt .log)'
    )
    parser.add_argument(
        '--ignore-mime', nargs='+', metavar='MIME', default=['text/plain'],
        help='List of MIME types to ignore (e.g. --ignore-mime image/gif)'
    )
    parser.add_argument(
        '-k', '--replace-ext', action='store_true',
        help='Replace existing extensions instead of appending the new one'
    )
    parser.add_argument(
        '-l', '--logfile', metavar='FILE',
        help='Save rename operations to a JSON log file'
    )
    parser.add_argument(
        '-u', '--undo', metavar='LOGFILE',
        help='Undo renames from a previous JSON log file'
    )

    args = parser.parse_args()

    setup_logging(args.verbose)

    if args.undo:
        logging.info(f'Undoing renames from {args.undo}')
        undo_from_log(args.undo, dry_run=args.dry_run, force=args.force)
    else:
        if not args.logfile:
            args.logfile = os.path.join(tempfile.gettempdir(), 'extfixer_' + str(int(datetime.now().timestamp())) + '.json')

        print(f'About to rename files under directory "{args.directory}"')
        sure = input('Are you sure? (y/n): ')
        if sure.lower() == 'y':
            changes = detect_and_rename(
                args.directory,
                recursive=args.recursive,
                dry_run=args.dry_run,
                force=args.force,
                ignore_ext=args.ignore_ext,
                ignore_mime=args.ignore_mime,
                replace_ext=args.replace_ext,
                log_file=args.logfile
            )

            if args.dry_run:
                print('No files were renamed (dry-run enabled).')
            elif changes > 0:
                print(f'{changes} files renamed successfully.')
            else:
                print(f'No files were renamed.')
        else:
            print(f'Cancelled.')


if __name__ == "__main__":
    main()

