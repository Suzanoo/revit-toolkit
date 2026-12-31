# Revit Toolkit engineering contract

This is the governing collaboration and verification document for this repository. README covers navigation and the pyRevit guide covers installation. Keep approved product behavior in the relevant product record and put gate status and evidence in milestone records. Reports, prototypes and checklists are evidence, never approval. Record dated superseding decisions with links instead of maintaining competing copies.

## Authority and sequence

1. PO owns product direction, scope, acceptance, risk and explicit exceptions. Current explicit PO decisions govern. Discussion does not authorize implementation. Stop on material contradictions, identify the conflicting sources and ask Coordinator to resolve them with PO.
2. Coordinator discusses the product with PO, prepares authorized briefs, propagates decisions, checks baseline and full handoff, explains tradeoffs and unresolved gates, and ends with only genuine numbered PO questions. Coordinator never accepts for PO.
3. Work Engineer reads current authority, accepted notes and relevant code/tests, verifies the baseline and delta, reuses existing patterns and challenges unsupported assumptions. Separate facts, executed results, proposals and open decisions. Investigate only when so authorized. Implement only the named scope and preserve unrelated work. Diagnose and correct defects within scope.
4. Engineer delivers evidence and stops. Coordinator reviews it, arranges missing native evidence, obtains PO review and records decisions. No self-acceptance or automatic next milestone. Stop for unresolved blockers, scope expansion, conflicts or unsafe effects.

## Evidence and ownership

Engineer owns focused checks, regressions, integration tests, safe failure and recovery simulation, package inspection and native execution wherever possible. Use disposable files and explicit destinations. No changes to live projects for tests. Inspect before and after transactions, persistence, reload, cleanup and ambiguous outcomes. Preserve startup behavior and native editing. Check distribution rights before bundling any content.

Record baseline, package identity, command, inputs, expected and observed state, executor, exact host/build, locale, engine, warnings, outputs and remaining risk. Distinguish PASS, FAIL, BLOCKED and NOT TESTED per gate. Documentation, math, mocks, static checks and headless runs cannot certify desktop behavior. Native success cannot certify PO acceptance. Only PO may waive a named gate explicitly. Record scope, reason and residual risk separately, never convert a waiver into PASS.

When a host is unavailable, Engineer investigates alternatives, prepares isolated fixtures and minimum safe steps with expected results and automated capture, and explains the precise missing capability. Coordinator arranges an authorized operator. Ask PO only for unavoidable access, an observation unavailable otherwise or product judgment. Never delegate routine QA, authoring or diagnosis to PO. Engineer reviews evidence and fixes failures before requesting a targeted rerun.

## Delivery and Git

Deliver a separate text handoff and complete new or changed files with repository-relative paths in the designated Revit project folder (/Revit/ unless explicitly directed otherwise). Verify retrieval, manifest and checksums. Identify proposed commit, evidence reused, exact results, gaps, pending decisions and stop state. Separate lab artifacts from integration files. Keep personal paths, raw project inputs and private logs out of source control. Review affected guides and references at delivery and closure, documenting changes or why none apply.

Work uses read-only repository inspection and performs no Git operations or GitHub writes. Coordinator is the designated Git operator under explicit PO authority. Acceptance alone grants no Git permission. Commit, push, merge, tag, release and deployment each require coverage by authorization. Preserve unrelated files. Verify the accepted delta and remote identifiers after authorized integration. Report discrepancies and stop. Coordinator records closure only with PO approval and required integration evidence.

## Provenance

Adapted from the [Coordinator contract](https://github.com/Suzanoo/progress-studio/blob/e766fa4e913eedc37ff79d95656b5231921eb817/docs/COORDINATOR_CONTRACT.md), [Engineer contract](https://github.com/Suzanoo/progress-studio/blob/e766fa4e913eedc37ff79d95656b5231921eb817/docs/ENGINEER_CONTRACT.md), [workflow](https://github.com/Suzanoo/progress-studio/blob/e766fa4e913eedc37ff79d95656b5231921eb817/docs/ENGINEER_WORKFLOW.md) and [Mapper engineering](https://github.com/Suzanoo/mapper/blob/b929c758e052e975cc4e79d354ca1468c9c3e667/docs/ENGINEERING.md). These revisions document provenance. Changes elsewhere do not silently change this contract.
