#!/usr/bin/env python3
import sys
import os
import re
import csv
import argparse

def parse_session_report(rtf_path):
    """
    Parses a DiGiCo Quantum session report (.rtf) file and extracts channel mapping.
    
    Returns a list of dicts: [{'channel': ch_num, 'name': name, 'input_route': input_route}]
    """
    if not os.path.exists(rtf_path):
        raise FileNotFoundError(f"Session report file not found: {rtf_path}")

    with open(rtf_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # RTF lines end with \par
    raw_lines = content.split(r'\par')

    in_input_section = False
    channels = []

    for line in raw_lines:
        line_str = line.strip()
        
        # Detect header line for Input Channels table
        if r'name' in line_str and r'input route' in line_str:
            in_input_section = True
            continue

        # Stop when encountering the next section table
        if in_input_section and any(sec in line_str for sec in [r'Aux Outputs', r'Group Outputs', r'Matrix', r'Control Groups']):
            break

        if in_input_section:
            # RTF columns are delimited by \tab
            parts = [p.strip() for p in line_str.split(r'\tab')]
            
            # Clean RTF tags (e.g. \b, \ul, \b0, \ulnone)
            cleaned_parts = []
            for p in parts:
                cleaned = re.sub(r'\\[a-zA-Z0-9]+ ?', '', p).strip()
                cleaned_parts.append(cleaned)

            # Check if row starts with channel number (e.g., '1', '15s', '137')
            if cleaned_parts and re.match(r'^\d+s?$', cleaned_parts[0]):
                ch_num = cleaned_parts[0]
                name = cleaned_parts[1] if len(cleaned_parts) > 1 else ''
                input_route = cleaned_parts[2] if len(cleaned_parts) > 2 else ''
                channels.append({
                    'channel': ch_num,
                    'name': name,
                    'input_route': input_route
                })

    return channels


def get_route_to_name_map(rtf_path):
    """
    Returns a dictionary mapping input_route -> channel_name.
    """
    channels = parse_session_report(rtf_path)
    mapping = {}
    for ch in channels:
        route = ch['input_route']
        name = ch['name']
        if route:
            mapping[route] = name
    return mapping


def main():
    parser = argparse.ArgumentParser(description="Extract input route and channel names from a DiGiCo Quantum session report (.rtf) to CSV.")
    parser.add_argument("report_file", help="Path to the session report file (e.g. 2026-07-05/2026-07-05.rtf)")
    parser.add_argument("-o", "--output", help="Optional output CSV file path. If not specified, outputs CSV to stdout.")

    args = parser.parse_args()

    channels = parse_session_report(args.report_file)

    fieldnames = ["channel", "name", "input_route"]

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
