# xmpTolrtemplate

Small Python utility to convert between Adobe Lightroom `.lrtemplate` preset files and `.xmp` presets.

This repository contains a converter that:
- Converts legacy `.lrtemplate` files into `.xmp` Camera Raw / Lightroom settings.
- Converts `.xmp` files back into `.lrtemplate` files that match the Lua table structure Lightroom expects.

## Features

- lrtemplate -> xmp: Parses common Lightroom settings from `.lrtemplate` (Lua table) text and writes an XMP file using the `http://ns.adobe.com/camera-raw-settings/1.0/` namespace.
- xmp -> lrtemplate: Parses XMP and emits a full `.lrtemplate` structure (Lua table) including generated GUIDs, `internalName`, `title`, `value.settings` block and `uuid` so Lightroom can import it.
- Command-line parameter `--xmp-dir` / `-d` to choose the input/output directory.

## Files

- `lrTemplateToXmp.py` — main script. Implements:
  - `lrtemplate_to_xmp(lrtemplate_data)` — build XMP from lrtemplate content.
  - `xmp_to_lrtemplate(xmp_data, internal_name=None)` — build lrtemplate content from XMP.
  - helper functions for parsing/formatting values, GUID generation, and zipping output XMP files (optional).
- `README.md` — this file.

## Usage

Run the script with Python 3. Example:

python lrTemplateToXmp.py --xmp-dir "C:\path\to\presets"

Behavior:
- The script will convert `.xmp` files in the specified folder into `.lrtemplate` files (using filename as `internalName` by default).
- Optionally it also converts any `.lrtemplate` files found back into `.xmp` and archives the XMP as `.xmp.zip`.

## Notes & limitations

- The converter focuses on the common Camera Raw / Develop parameters used in presets. Some specialized or custom keys may not round-trip perfectly.
- Tone curves are converted to/from a simple comma- or space-separated numeric representation suitable for lrtemplate tone arrays.
- The script auto-generates GUIDs for `id` and `value.uuid` when creating `.lrtemplate` files. If you need to preserve exact IDs/titles, include them in source data or modify the script to map them explicitly.
- Intended for offline/filesystem conversions. It does not interact with Lightroom's catalog or API.

## Inspiration

This project was inspired by and borrows the idea of programmatic lrtemplate <-> xmp formatting from the lrtemp2xmp.py project:

https://github.com/lavalava45/LRtemplate2XMPFormatter/blob/main/lrtemp2xmp.py

That repository demonstrates parsing Lightroom preset structures and formatting XMP output. This script adapts the approach for two-way conversion and the specific lrtemplate structure required by Lightroom import.

## Contributing / Improvements

- Add support for additional Camera Raw tags if you encounter missing keys.
- Improve robust parsing of Lua tables (currently uses regex / simple parsing; a dedicated Lua parser would be more reliable).
- Add unit tests and example presets for validation.
