# Forgotten Frontier — temporary OpenGOAL build diagnostics

This is a temporary debugging layer for the pinned Jak 3 mod base. It records durable phase checkpoints so an abrupt compiler exit can be localized without relying on the final console output.

## Scope and safety

- Audited against whozghiar/jak-project commit 693a6e9a6808d9585e71016584f691b73401f0b3, the exact base used by bootstrap_frontier_mod_base.py.
- Installs a small header plus checkpoints in only:
  - goalc/build_level/jak3/build_level.cpp
  - goalc/build_level/collide/jak3/collide.cpp
- Writes log/frontier-diagnostics.log, flushing every checkpoint.
- Records GLTF extraction counts, collision face/fragment/table counts, main collision grid bounds and dimensions, GOAL serialization, and FR3 generation.
- Logs C++ exceptions and rethrows them, preserving the original failure behavior.
- Keeps byte-for-byte backups and a SHA-256 manifest. The remover refuses to overwrite files that changed after installation.
- Does not touch goalc/build_level/common/build_level.cpp; this deliberately preserves the local FR3-directory fix already made during the current debugging session.
- Does not modify game assets, GOAL registrations, ISO files, or the vanilla game installation.

The instrumentation is diagnostic only. It does not repair geometry, change collision algorithms, or prove that a build succeeds.

## Install

From the root of the Forgotten Frontier repository, in PowerShell:

~~~powershell
python .\tools\install_frontier_diagnostics.py "$HOME\forgotten-frontier-mod-base" --check
~~~

If preflight passes:

~~~powershell
python .\tools\install_frontier_diagnostics.py "$HOME\forgotten-frontier-mod-base"
~~~

The installer verifies the exact pinned Git commit and every source anchor before changing anything. It refuses to patch a different source revision.

## Optional native crash dumps (Windows)

The phase log catches C++ exceptions and records the last checkpoint before a native crash. To also ask Windows Error Reporting to retain up to two full dumps for goalc.exe, run:

~~~powershell
.\tools\configure_frontier_crash_dumps.ps1
~~~

This changes only the current Windows user's WER setting for goalc.exe; it does not require changing the game or compiler. Full dumps can be large. They are stored under:

~~~text
%LOCALAPPDATA%\ForgottenFrontier\CrashDumps
~~~

Disable the per-process setting after debugging:

~~~powershell
.\tools\configure_frontier_crash_dumps.ps1 -Disable
~~~

## Run and inspect

Run the normal build command already used for this checkout. Do not start the game or debugger as part of this diagnostic pass.

After the compiler exits, inspect the last checkpoints:

~~~powershell
Get-Content "$HOME\forgotten-frontier-mod-base\log\frontier-diagnostics.log" -Tail 100
~~~

Search for exception records and the final checkpoint:

~~~powershell
Select-String -Path "$HOME\forgotten-frontier-mod-base\log\frontier-diagnostics.log" -Pattern 'EXCEPTION|UNWIND|CHECKPOINT' | Select-Object -Last 80
~~~

The last CHECKPOINT identifies the last completed operation; an enclosing UNWIND or EXCEPTION record indicates a C++ exception. If the process terminates without either, inspect the optional Windows crash dump and the last durable checkpoint. A dump is useful for native access violations/assertion failures; it is not guaranteed for forced termination or power loss.

## Remove after diagnosis

Once the build problem is fixed and the temporary diagnostics are no longer needed:

~~~powershell
python .\tools\install_frontier_diagnostics.py "$HOME\forgotten-frontier-mod-base" --remove
~~~

The remover verifies SHA-256 hashes before restoring the original build_level.cpp and collide.cpp from the saved backups. It leaves the separate common/build_level.cpp FR3-directory fix intact. If either instrumented source file was edited after installation, removal stops rather than overwriting those edits; inspect and reconcile them manually.

## Validation boundary

Installing the diagnostics and passing installer preflight are not a build result. The actual OpenGOAL compile still has to run on the user's machine. This repository does not contain the local compiler, game installation, or ISO, so it cannot produce or validate the real frontier.go or load the level in-game.
