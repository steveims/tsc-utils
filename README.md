# tsc-utils

Two Python scripts vibe-coded (Gemini) to rename Reaper files by replacing the input route with the channel name (e.g. "01-Stage 1-260705_1107.wav" renamed to "01-Oboe-260705_1107.wav").

`extract_session_report.py` extracts fields from a Digico session report:

```bash
$ python extract_session_report.py 2026-07-05.rtf -o channels.csv
Extracted 137 channels to 'channels.csv'.

$ cat 2026-12-06a.csv 
type,channel,name,input_route,merge_input,insert_a,insert_b,outputs,preset,layer_bank
Input Channel,1,Kick,D 1,,Dante 1:49,Kick,KlangA 1; KlangB 1; Mon 1,,L: L1 B2
Input Channel,2,Snare,D 2,,Dante 1:50,Snare,KlangA 2; KlangB 2; Mon 2,,L: L1 B2
...
```


`rename_reaper_files.py` uses the CSV to rename all files in the specified Media folder:

```bash
$ python rename_reaper_files.py channels.csv 2026-07-05/Media
Processing directory '2026-07-05/Media' using CSV 'channels.csv'...

Renamed: '01-Stage 1-260705_1107.wav' -> '01-Oboe-260705_1107.wav'
Renamed: '02-Stage 2-260705_1107.wav' -> '02-Clarinet 1-260705_1107.wav'
Renamed: '03-Stage 3-260705_1107.wav' -> '03-Clarinet 2-260705_1107.wav'
...
```


You can optionally do a dry run on the renaming:

```bash
$ python rename_reaper_files.py channels.csv 2026-07-05/Media --dry-run
[DRY RUN] Processing directory '2026-07-05/Media' using CSV 'channels.csv'...

[DRY RUN] Rename: '01-Stage 1-260705_1107.wav' -> '01-Oboe-260705_1107.wav'
[DRY RUN] Rename: '02-Stage 2-260705_1107.wav' -> '02-Clarinet 1-260705_1107.wav'
[DRY RUN] Rename: '03-Stage 3-260705_1107.wav' -> '03-Clarinet 2-260705_1107.wav'
...
```
