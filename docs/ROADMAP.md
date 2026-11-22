# Roadmap

## M0: Repository Baseline

- [x] Initialize the empty repository.
- [x] Define project goals and safety boundaries.
- [x] Add architecture and status documentation.
- [x] Add solution and project structure.
- [x] Add CI build.

## M1: Core Contracts

- [x] Define named pipe commands and responses.
- [x] Define telemetry models.
- [x] Add validation and unit tests.
- [x] Add profile schema.

## M2: Privileged Worker

- [x] P/Invoke `libryzenadj` through a narrow adapter behind `--enable-hardware`.
- [x] Add RyzenAdj source submodule and reproducible Windows build script.
- [x] Detect CPU family, SMU interface, PM table, and supported fields.
- [x] Expose read-only capability and telemetry snapshots over the named pipe.
- [x] Implement validated target writes with mandatory read-back and restore.
- [x] Implement AC/battery target application with read-back verification.
- [x] Implement safe shutdown and single-instance behavior.
- [x] Add diagnostic logging.

## M3: Native GUI

- [x] Migrate the current WinForms layout.
- [x] Add tray menu, close-to-tray, and single-instance wake-up.
- [x] Add in-app write unlock with a consent dialog and persisted state.
- [x] Expose the same write unlock/relock flow from the tray menu.
- [x] Show effective limits and firmware clamps.
- [x] Add editable presets and profile-aware ranges.
- [x] Add worker connection state and automatic restart after conflicts clear.
- [x] Add persistent tag-style simple mode, two-column advanced mode, and
  always-on-top control.
- [x] Rework compact mode into a horizontal preset strip, live target hero,
  four-column telemetry matrix, and persistent write-state status bar.
- [x] Verify compact mode at 125% scaling with real screenshots and controlled
  10 W/12 W write/readback tests.
- [x] Add editable native quick presets with backward-compatible persistence
  and direct tray-menu application commands.
- [x] Add schema-1 native GUI diagnostics export with an explicit privacy block
  and no paths, process IDs, logs, or upload.
- [x] Add persistent native simple/advanced modes, live compact dashboard,
  immediate simple-mode presets, tray mode controls, and always-on-top.

## M4: Compatibility

- [x] Add detection profiles for AMD mobile generation families `0-15`
  (conservative fallbacks; per-device verification still required).
- [x] Add conservative RyzenAdj-family profiles and matching tests for
  additional generations pending physical-device evidence.
- [x] Create a hardware matrix with verified, experimental, and unsupported
  states.
- [x] Add a diagnostics export that contains no secrets.
- [x] Add a packaged read-only collector that creates a sanitized compatibility
  report without opening the GUI.
- [ ] Test at least two physical AMD laptops when available.

## M5: Packaging

- [x] Portable ZIP build.
- [x] Installer with scheduled-task setup.
- [x] Upgrade and uninstall flow.
- [x] Version metadata and embedded icons shared by GUI and worker.
- [x] GitHub Actions release artifacts.

## M6: Release Documentation

- [x] README screenshot.
- [x] Installation and recovery guide.
- [x] Supported hardware guide.
- [x] Security and driver warning.
- [x] Third-party notices.
- [x] Engineering redistribution review with LGPL/GPL, MIT, and BSD notices.
- [x] Release checklist and compatibility report template.
- [x] Chinese project-introduction draft.

## M7: Public Launch

- [x] Release candidate validation with a clean local release gate.
- [x] Finalize Chinese project introduction for review.
- [x] Feature screenshots and terminal-free demo recording.
- [x] Promotional video script and rendered draft.
- [x] GitHub release (`v1.0.43`, 2026-11-20, owner-approved; assets verified by
      proxy download SHA256 comparison).
- [x] Bilibili upload and description (`BV1zbypzoEXb`, 2026-11-22,
      owner-published; CC0 music credit in the description).

