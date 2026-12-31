# Revit Toolkit — Family Studio & MyTools (pyRevit)

Collection of custom Revit automation tools built with **pyRevit** and the Autodesk Revit API.

> **Design principle:** Keep Revit startup lightweight. Load ribbon commands; execute model work on demand.

## Family Studio

[Install and use FamilyStudio.extension](docs/FAMILY_STUDIO.md) for native Obround Structural Columns in Revit 2026. This extension is independent of MyTools. See the [engineering contract](docs/ENGINEERING.md) for responsibilities and evidence.

## MyTools overview

This repository contains `MyTools.extension` and its `MyTools.tab` ribbon. Current panels include `CAD Tools`, `DL_Length`, `Export`, `Floor`, `QTY`, and `Tag`. Shared Python helpers are under `MyTools.extension/lib`.

The original README documented the earlier **Grid Decision Manager V2** concept. Its notes are preserved below, but they should not be mistaken for a current inventory of implemented buttons.

## Export Images

Path: `MyTools.extension/MyTools.tab/Export.panel/ExportImage.pushbutton`

The existing command offers:

- **Current View** and **Pick Sheets** modes; the latter selects multiple non-placeholder sheets from a dialog.
- **PNG/JPG**, **150/300/600 DPI**, and **5000/8000/10000 px** menu options (as currently coded).
- Destination folder selection; a `SheetNumber - SheetName` filename base for sheets.

Revit can adjust the actual generated filename. Native image export was demonstrated during development and a sheet-picker `ViewSheet.item` error was corrected, but this does **not** establish complete regression coverage or compatibility with all Revit versions.

## Quick setup on Windows

1. Install a pyRevit release compatible with your Revit version. The initial local trial used **Revit 2025.3** with **pyRevit 6.1.0** on Windows via Boot Camp.
2. Put the extension in a dedicated parent folder, for example:

   ```text
   C:\Users\Suzanoo\Documents\myRevit\
   └── MyTools.extension
       ├── MyTools.tab
       │   └── Export.panel
       │       └── ExportImage.pushbutton
       │           ├── script.py
       │           └── bundle.yaml
       └── lib
   ```

3. Under **pyRevit → Settings → Custom Extension Directories**, add **`C:\Users\Suzanoo\Documents\myRevit`**, **not** `C:\Users\Suzanoo\Documents\myRevit\MyTools.extension`.
4. Click **Save Settings and Reload**. Confirm the `MyTools` ribbon tab is present.
5. If no button appears, verify `.extension`, `.tab`, `.panel`, `.pushbutton` folder suffixes and `script.py` (not `script.py.txt`).

Basic scripts running inside pyRevit do not require an independently installed system Python, Miniconda, or Anaconda. Dependencies and Python version support depend on the selected pyRevit engine.

**Detailed setup, loading behavior, performance principles and troubleshooting:** [pyRevit Guide](docs/PYREVIT_GUIDE.md).

## Engineering principles

1. **On demand:** Normal ribbon-button scripts execute when clicked, not all at Revit startup. Do not add unnecessary `startup.py` logic or persistent hooks.
2. **Lazy dependencies:** Defer expensive imports, file reads and large element collections until needed.
3. **Small, modular commands:** Keep the entrypoint short; share useful business logic under `lib`.
4. **Safe Revit API use:** Validate document state and inputs; use transactions when modifying the model; honor Revit API execution-context constraints.
5. **No surprise writes:** Require deliberate user action and explicit output destinations.
6. **Measure performance:** Check startup/reload time, memory and command latency before claiming an optimization.
7. **Verify natively:** Record tested Revit/pyRevit versions, real results, failures, and untested cases separately.

## Grid Decision Manager V2 — historical design note

The earlier design described a Grid ribbon with `Load CSV`, `DESIGN`, `FIELD`, `ADJUST`, `ACTIVE`, and `Compare` commands. Intended behavior:

- `Load CSV`: choose grid CSV and meta CSV; remember paths for the session.
- `DESIGN/FIELD/ADJUST/ACTIVE`: show the grids associated with the chosen mode.
- `Compare`: display three positional values in a dialog.
- Horizontal grid CSV: read top-to-bottom and reverse in the script for correct Revit direction.
- Vertical grid CSV: read left-to-right normally.

Its formerly proposed merge location was `Documents/cad_revit_toolkit/pyrevit/MyTools.extension`. This is a historical project path, **not** the recommended path to enter under **Custom Extension Directories**; add the containing parent directory instead.

The V2 plan had no `Save Decision` button and did not write `active_mode` back to CSV. These notes preserve design history without asserting that all described commands are currently implemented.

## References

- [pyRevit repository](https://github.com/pyrevitlabs/pyRevit)
- [pyRevit documentation](https://docs.pyrevitlabs.io/)
