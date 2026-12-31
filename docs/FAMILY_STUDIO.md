# Family Studio for Revit 2026

MS-2 accepted with documented limitations · 2026-12-31.

## Install

Use pyRevit with the IronPython 2.7 engine attached to Revit 2026. See the [pyRevit guide](PYREVIT_GUIDE.md) for host setup. In pyRevit Settings, add the **parent** of FamilyStudio.extension under Custom Extension Directories. In the submission this is the extracted repo folder. If the repository parent is already registered, reload once without adding another copy. Keep MyTools.extension separate. No startup scripts or background model hooks are required.

## Create a column

1. Open a project and select **Family Studio → Structural Columns → Obround Column**.
2. Enter overall L along the straight sides and overall B across them, including the rounded ends in L. The diagram scales both axes together. Use millimeters without thousands separators. A comma or dot is a decimal separator. Defaults are 1800 and 800. The first Type takes its name from the dimensions. Future edits in Revit do not rename the Type automatically.
3. Enter a Family name without .rfa. The default is SC_Obround.
4. Check the template path. Use the stock **Metric Structural Column.rft** with English reference names. Discovery looks under the configured FamilyTemplatePath and its immediate children for Structural Column filenames, preferring the metric filename. Browse to a trusted alternate if needed. A filename is only a suggestion. Create opens an unsaved document for compatibility checks before authoring.
5. Pick an existing folder. **Save Family** writes only the RFA. **Save & Load into Project** also loads into the active writable project. Click **Create Family** once. Cancel or close before submission to discard the request. Dismissing a picker keeps the prior selection.
6. Use the reported path to open the Family independently. Place it with the native Structural Column tool. Duplicate a Type before changing just one size. Edit L and B under Dimensions. Revit controls Base Level, Top Level and offsets.

## Limits and recovery

- The template must be empty, two-level structural column, with the lower level at zero, plan and elevation, Width and Depth Length labels, Front, Back, Left, Right and Center (Left/Right) planes. Use a single seed type or an untyped template. Custom or translated content can fail compatibility or subsequent geometry checks. Generic Models are unsuitable. The reference height is 3500 mm.
- Both B and L minus B must exceed the greater of 0.8 mm and the host short-curve tolerance rounded upward to six decimal places in mm. This is an input guard. Native solving can still reject extreme sizes. No automatic resizing. The R4C calculated HalfStraight remains under Constraints. Avoid invalid Edit Type values. Family Editor invalid-input recovery remains unverified.
- Existing files are protected. Change the folder or name. A project name collision requires a different name or Save only. If loading fails after saving, keep the RFA, inspect the target project and use Revit Load Family as appropriate. Creation never places instances.
- A failed compatibility, regeneration or geometry check stops the operation before SaveAs. If Revit reports a save or close problem, inspect the indicated path and any open document before retrying.

[Engineering responsibilities](ENGINEERING.md) · Autodesk Revit 2026 API [FamilyTemplatePath](https://help.autodesk.com/view/RVT/2026/ENU/?guid=3f01c0da-ac5b-129c-1dea-7b9f766491d2) and [LoadFamily conflict behavior](https://help.autodesk.com/view/RVT/2026/ENU/?guid=6a91dc8e-6c2b-52b9-dfc4-d56fa472852b).


## Milestone closure — 2026-12-31

- MS-0: Investigation accepted.
- MS-1: Native parametric column accepted with limitations.
- MS-2: Product Owner acceptance PASS.
- Native host: Revit 2026.1, build 26.1.0.35, IronPython 2.7.12.
- Core native geometry, save/load, type editing, levels and offsets verified.
- Invalid native dimension handling remains incomplete.
- DPI evidence covers 100% scaling only.
- Full MyTools native regression and independent clean-session
  verification remain incomplete.
- Offline tests reported by Engineer: MS-2 21/21, R4C 32/32.
- Temporary Lab and MS2 Check removed from the ribbon by PO.
- No additional objects or parameters authorized.

Acceptance does not convert incomplete engineering gates into PASS.