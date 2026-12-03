#!/usr/bin/env python3
import sys
import os
import re
import csv
import argparse

def sanitize_filename(name):
    """
    Sanitizes a channel name to be safe for filenames across operating systems.
    Removes characters like *, >, <, :, ", /, \, |, ?
    """
    clean = re.sub(r'[\\/*?:\">|<]', '', name).strip()
    return clean

def load_csv_mapping(csv_path):
    """
    Reads the CSV file and returns a dictionary mapping input_route -> channel name
    for Input Channel rows.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    mapping = {}
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if 'type' in row and (row.get('type') or '').strip() != 'Input Channel':
                continue
            route = (row.get('input_route') or '').strip()
            name = (row.get('name') or '').strip()
            if route and name:
                mapping[route] = name
    return mapping

def rename_files(csv_path, media_dir, dry_run=False):
    """
    Renames Reaper .wav files in media_dir by replacing input route with channel name.
    """
    if not os.path.isdir(media_dir):
        raise NotADirectoryError(f"Media directory not found: {media_dir}")

    route_map = load_csv_mapping(csv_path)
    
    files = sorted(os.listdir(media_dir))
    renamed_count = 0
    skipped_count = 0

    mode_label = "[DRY RUN] " if dry_run else ""
    print(f"{mode_label}Processing directory '{media_dir}' using CSV '{csv_path}'...\n")

    for filename in files:
        if not filename.endswith('.wav'):
            continue

        # Reaper file pattern: <track_num>-<input_route>-<timestamp>.wav
        match = re.match(r'^(\d+)-(.*?)-(\d+_\d+)\.wav$', filename)
        if not match:
            # Skip files that don't match the expected pattern
            continue

        track_num, input_route, timestamp = match.groups()

        if input_route in route_map:
            raw_channel_name = route_map[input_route]
            clean_channel_name = sanitize_filename(raw_channel_name)

            # Construct new filename
            new_filename = f"{track_num}-{clean_channel_name}-{timestamp}.wav"

            if filename == new_filename:
                # No change needed
                continue

            old_path = os.path.join(media_dir, filename)
            new_path = os.path.join(media_dir, new_filename)

            if dry_run:
                print(f"{mode_label}Rename: '{filename}' -> '{new_filename}'")
            else:
                os.rename(old_path, new_path)
                print(f"Renamed: '{filename}' -> '{new_filename}'")

            renamed_count += 1
        else:
            print(f"{mode_label}Skipped (no route match for '{input_route}'): '{filename}'")
            skipped_count += 1

    print(f"\n{mode_label}Summary: {renamed_count} file(s) {'would be ' if dry_run else ''}renamed, {skipped_count} file(s) skipped.")

def main():
    parser = argparse.ArgumentParser(description="Rename Reaper WAV files by replacing console input route with channel name.")
    parser.add_argument("csv_file", help="Path to the mapping CSV file (e.g. 2026-07-05/channels.csv)")
    parser.add_argument("media_dir", help="Path to the directory of Reaper WAV files (e.g. 2026-07-05/Media)")
    parser.add_argument("--dry-run", action="store_true", help="Perform a dry run without actually renaming files on disk.")

    args = parser.parse_args()

    rename_files(args.csv_file, args.media_dir, dry_run=args.dry_run)

if __name__ == "__main__":
    main()
