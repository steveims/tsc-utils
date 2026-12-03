#!/usr/bin/env python3
import sys
import os
import re
import csv
import argparse

SECTION_CONFIG = {
    'Input Channels': {'type': 'Input Channel', 'pattern': re.compile(r'^\d+s?$'), 'col2_field': 'input_route'},
    'Aux Outputs': {'type': 'Aux Output', 'pattern': re.compile(r'^A\d+s?$'), 'col2_field': 'merge_input'},
    'Group Outputs': {'type': 'Group Output', 'pattern': re.compile(r'^G\d+s?$'), 'col2_field': 'merge_input'},
    'Matrix Outputs': {'type': 'Matrix Output', 'pattern': re.compile(r'^M\d+s?$'), 'col2_field': 'merge_input'},
}

KNOWN_SECTIONS = {
    'Input Channels',
    'Aux Outputs',
    'Group Outputs',
    'Matrix Inputs',
    'Matrix Outputs',
    'Control Groups',
    'Talkback Input',
}


def _strip_rtf_tags(text):
    """Strips RTF control words from a string."""
    return re.sub(r'\\[a-zA-Z0-9]+ ?', '', text).strip()


def _col(parts, index):
    """Returns the column value at index, or an empty string if out of range."""
    return parts[index] if len(parts) > index else ''


def parse_session_report(rtf_path):
    """
    Parses a DiGiCo Quantum session report (.rtf) file and extracts Input Channels, Aux Outputs, Group Outputs, and Matrix Outputs.

    Returns a list of dicts: [{'type': row_type, 'channel': ch_num, 'name': name, 'input_route': input_route, 'merge_input': merge_input, 'insert_a': insert_a, 'insert_b': insert_b, 'outputs': outputs, 'preset': preset, 'layer_bank': layer_bank}]
    """
    if not os.path.exists(rtf_path):
        raise FileNotFoundError(f"Session report file not found: {rtf_path}")

    with open(rtf_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # RTF lines end with \par
    raw_lines = content.split(r'\par')

    current_section = None
    in_table = False
    channels = []

    for line in raw_lines:
        line_str = line.strip()

        if r'\tab' not in line_str:
            cleaned_line = _strip_rtf_tags(line_str)
            if cleaned_line in KNOWN_SECTIONS:
                current_section = cleaned_line
                in_table = False
                continue

        if current_section not in SECTION_CONFIG:
            continue

        # Detect table header line ('input route' for Input Channels, 'merge input' for Output sections)
        if not in_table and r'name' in line_str and (r'input route' in line_str or r'merge input' in line_str):
            in_table = True
            continue

        if not in_table:
            continue

        # RTF columns are delimited by \tab
        cleaned_parts = [_strip_rtf_tags(p) for p in line_str.split(r'\tab')]

        section_cfg = SECTION_CONFIG[current_section]
        if cleaned_parts and section_cfg['pattern'].match(cleaned_parts[0]):
            output_val = _col(cleaned_parts, 5)
            row = {
                'type': section_cfg['type'],
                'channel': cleaned_parts[0],
                'name': _col(cleaned_parts, 1),
                'input_route': '',
                'merge_input': '',
                'insert_a': _col(cleaned_parts, 3),
                'insert_b': _col(cleaned_parts, 4),
                'outputs': [output_val] if output_val else [],
                'preset': _col(cleaned_parts, 6),
                'layer_bank': _col(cleaned_parts, 7),
            }
            row[section_cfg['col2_field']] = _col(cleaned_parts, 2)
            channels.append(row)
        elif channels:
            # Continuation lines can carry additional outputs for the current channel
            output_val = _col(cleaned_parts, 5)
            if output_val:
                channels[-1]['outputs'].append(output_val)

    for ch in channels:
        ch['outputs'] = '; '.join(ch['outputs'])

    return channels


def get_route_to_name_map(rtf_path):
    """
    Returns a dictionary mapping input_route -> channel_name for input channels.
    """
    channels = parse_session_report(rtf_path)
    mapping = {}
    for ch in channels:
        if ch['type'] != 'Input Channel':
            continue
        route = ch['input_route']
        name = ch['name']
        if route:
            mapping[route] = name
    return mapping


def main():
    parser = argparse.ArgumentParser(description="Extract input channel, aux output, group output, and matrix output details from a DiGiCo Quantum session report (.rtf) to CSV.")
    parser.add_argument("report_file", help="Path to the session report file (e.g. 2026-07-05/2026-07-05.rtf)")
    parser.add_argument("-o", "--output", help="Optional output CSV file path. If not specified, outputs CSV to stdout.")

    args = parser.parse_args()

    channels = parse_session_report(args.report_file)

    fieldnames = ["type", "channel", "name", "input_route", "merge_input", "insert_a", "insert_b", "outputs", "preset", "layer_bank"]

    if args.output:
        with open(args.output, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(channels)
        print(f"Extracted {len(channels)} channels to '{args.output}'.")
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(channels)


if __name__ == "__main__":
    main()
