# pyRevit — Setup, Loading Model & Design Principles

A durable reference for `Suzanoo/revit-toolkit`. **These are architecture guidelines, not benchmark results.**

## 1. Loading is not execution

At Revit startup or after a pyRevit reload, pyRevit discovers enabled custom extensions and prepares ribbon commands. It does **not** automatically execute each normal `script.py` behind every ribbon button. A pushbutton normally runs its script when a user clicks it.

More bundles may increase ribbon discovery/setup time, but that is different from all scripts running in the background. Examine `startup.py`, hooks, persistent state/engines, heavy module imports and added services when startup or idle performance worsens.

There is no universal **load once** guarantee that eliminates all extension loading cost. Engine reuse and Rocket Mode (when supported by the installed version) concern interpreter reuse, not skipping ribbon discovery; persistent engines may retain memory. Test before enabling optimizations.

## 2. Critical setup reminder: use the parent folder

Example structure:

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

In **pyRevit → Settings → Custom Extension Directories**, add:

```text
C:\Users\Suzanoo\Documents\myRevit
```

Do **not** add:

```text
C:\Users\Suzanoo\Documents\myRevit\MyTools.extension
```

pyRevit searches *inside* the registered directory for `.extension` folders. Select **Save Settings and Reload** and check the `MyTools` tab. In our original setup, the ribbon was missing until this parent-path error was corrected.

## 3. Runtime and installation

The initial host trial used a MacBook Pro 2016 running Windows through Boot Camp, Revit 2025.3 and pyRevit 6.1.0. These are observed versions, not universal compatibility guarantees.

Basic `from pyrevit import revit, forms` and `Autodesk.Revit.DB` tools execute in pyRevit's supported Python engine within the Revit process. They do not require a separate Windows Python or a Conda environment. Installed pyRevit version and selected engine determine interpreter and third-party dependency compatibility.

A local copy of an extension and its Git repository checkout may be different directories. Verify which path Revit loads before modifying code.

## 4. Real repository architecture

A simplified directory tree, not a full listing of buttons:

```text
MyTools.extension/
├── MyTools.tab/
│   ├── CAD Tools.panel/
│   ├── DL_Length.panel/
│   ├── Export.panel/
│   │   └── ExportImage.pushbutton/
│   │       ├── script.py
│   │       └── bundle.yaml
│   ├── Floor.panel/
│   ├── QTY.panel/
│   └── Tag.panel/
└── lib/
    ├── compare_report.py
    ├── csv_io.py
    ├── grid_engine.py
    ├── revit_ops.py
    └── state_store.py
```

### Principles for new tools

1. **One pain point per command.** Keep each `script.py` an understandable UI/orchestration entrypoint.
2. **Run on demand.** Avoid expensive work during ribbon discovery and avoid `startup.py`, event hooks, timers or background processes without a documented need and shutdown strategy.
3. **Lazy loading.** Only import expensive dependencies or collect/parse large BIM datasets inside the command that uses them.
4. **Share logic carefully.** Reusable functions belong under `lib`, but do not create large caches or initialize the whole toolkit just to call one helper.
5. **Protect document integrity.** Validate input, current document and selections; use explicit Revit transactions for model changes; respect API threading and event-context restrictions.
6. **Make failure truthful.** Cancel should not appear as an export failure; partial batch failures should be identified rather than hidden by a generic success dialog.
7. **Avoid unmanaged state.** Release owned resources and avoid holding unnecessary Revit objects across invocations.
8. **Version deliberately.** Verify API/engine features natively for each target Revit and pyRevit version.
9. **Test functionality and failure paths.** Regression tests are an engineering responsibility where technically feasible; native Revit checks are still needed for host behavior.
10. **Measure before optimizing.** Compare startup/reload time and memory under equivalent conditions.

## 5. Troubleshooting

| Symptom | First checks |
|---|---|
| `MyTools` tab missing | Is the **parent directory** registered? Did you click Save Settings and Reload? |
| Tab exists, button missing | Check `.tab/.panel/.pushbutton` names, `script.py`, bundle metadata and loading logs. |
| Button does not run | Read traceback; check Python engine, syntax and current Revit document context. |
| `ViewSheet` has no attribute `item` | Sheet picker may return the underlying element rather than the wrapper. Support both representations. |
| Export success but file hard to find | Examine actual Revit-generated names and files in the selected destination. |
| Startup feels slow | Compare with custom extensions disabled; inspect startup scripts/hooks and memory usage rather than counting buttons. |

Enable Windows File Explorer → **View → File name extensions** when checking for accidental `script.py.txt` files.

## 6. Performance verification

Before describing a tool as lightweight or production-ready, record:

- Windows, Revit, pyRevit and engine versions.
- Startup/reload duration with vs. without the extension under comparable conditions.
- Idle RAM after launch, peak RAM during commands, and repeated-command memory trend.
- Normal use, cancel, invalid selection, unwritable paths, unsupported views, exception paths and partial batch output.
- Real exported files and actual format/naming/dimensions when validating image settings.
- Explicit PASS / FAIL / NOT TESTED status for each relevant scenario.

## 7. Export Images reference

The checked-in `ExportImage.pushbutton/script.py` currently exposes **Current View / Pick Sheets**, **PNG/JPG**, **150/300/600 DPI**, and **5000/8000/10000 px**. It uses Revit `Document.ExportImage`, `ImageExportOptions`, and `SetViewsAndSheets` for selected sheets. Inspect native output for exact filenames and pixel dimensions; the UI option labels alone do not prove those output properties.

This documentation update does not change implementation, authorize new features, or claim full regression acceptance.
