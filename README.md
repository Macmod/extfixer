# extfixer

A simple utility to **fix incorrect/missing extensions** across multiple files.

It detects the MIME type of files using the `file` command (based on magic bytes) and renames files to one of the "correct" extensions for that MIME type.

## Usage

```
usage: extfixer [-h] [-r] [-n] [-f] [-v] [--ignore-ext EXT [EXT ...]] [--ignore-mime MIME [MIME ...]] [-k] [-l FILE] [-u LOGFILE] [directory]

A simple utility to fix incorrect/missing extensions across multiple files.

positional arguments:
  directory             Target directory (default: current directory)

options:
  -h, --help            show this help message and exit
  -r, --recursive       Recursively scan subdirectories
  -n, --dry-run         Preview changes without renaming
  -f, --force           Force overwrite if target filename exists
  -v, --verbose         Increase output verbosity (-v for debug)
  --ignore-ext EXT [EXT ...]
                        List of extensions to ignore (e.g. --ignore-ext .txt .log)
  --ignore-mime MIME [MIME ...]
                        List of MIME types to ignore (e.g. --ignore-mime image/gif)
  -k, --replace-ext     Replace existing extensions instead of appending the new one
  -l, --logfile FILE    Save rename operations to a JSON log file
  -u, --undo LOGFILE    Undo renames from a previous JSON log file
```

## Installation

Only requires **Python 3.6+** and the `file` command.

Just `$ sudo python3 setup.py install` and be happy.

## License
The MIT License (MIT)

Copyright (c) 2023 Artur Henrique Marzano Gonzaga

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
