#!/usr/bin/env python3
"""Install or remove temporary, reversible diagnostics in a pinned Jak 3 mod base.

Run from the Forgotten Frontier repository:
  python tools/install_frontier_diagnostics.py ../forgotten-frontier-mod-base
  python tools/install_frontier_diagnostics.py ../forgotten-frontier-mod-base --check
  python tools/install_frontier_diagnostics.py ../forgotten-frontier-mod-base --remove

The installer edits only build_level.cpp and collide.cpp, creates byte-for-byte
backups, and does not touch the user's existing common/build_level.cpp fix.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINNED_BASE = "693a6e9a6808d9585e71016584f691b73401f0b3"
HEADER_SOURCE = ROOT / "tools/diagnostics/FrontierBuildDiagnostics.h"
HEADER_REL = Path("goalc/build_level/common/FrontierBuildDiagnostics.h")
MANIFEST_NAME = ".frontier-diagnostics-manifest.json"
BACKUP_SUFFIX = ".frontier-diagnostics.bak"

BUILD_REL = Path("goalc/build_level/jak3/build_level.cpp")
COLLIDE_REL = Path("goalc/build_level/collide/jak3/collide.cpp")


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)


def patch_build_level(source: str) -> str:
    source = replace_once(
        source,
        '#include "build_level.h"\n',
        '#include "build_level.h"\n'
        '#include "goalc/build_level/common/FrontierBuildDiagnostics.h"\n',
        "build_level include",
    )
    signature = (
        "                     bool gen_fr3) {\n"
    )
    source = replace_once(
        source,
        signature,
        signature
        + "  try {\n"
        '    frontier_build_diagnostics::Scope build_scope("run_build_level");\n'
        '    frontier_build_diagnostics::checkpoint("run_build_level: entered");\n',
        "run_build_level entry",
    )
    source = replace_once(
        source,
        "  auto level_json = parse_commented_json(\n",
        '  frontier_build_diagnostics::checkpoint("descriptor: parsing");\n'
        "  auto level_json = parse_commented_json(\n",
        "descriptor parse begin",
    )
    source = replace_once(
        source,
        "      file_util::read_text_file(file_util::get_file_path({input_file})), input_file);\n",
        "      file_util::read_text_file(file_util::get_file_path({input_file})), input_file);\n"
        '  frontier_build_diagnostics::checkpoint("descriptor: parsed");\n',
        "descriptor parse end",
    )
    source = replace_once(
        source,
        "  gltf_mesh_extract::extract(mesh_extract_in, mesh_extract_out);\n",
        "  frontier_build_diagnostics::checkpoint(\"gltf: extraction begin\");\n"
        "  gltf_mesh_extract::extract(mesh_extract_in, mesh_extract_out);\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "gltf: extraction end | collision_faces=" +\n'
        "      std::to_string(mesh_extract_out.collide.faces.size()) +\n"
        '      " | tfrag_draws=" + std::to_string(mesh_extract_out.tfrag.normal_strip_draws.size()) +\n'
        '      " | tie_draws=" + std::to_string(mesh_extract_out.tie.base_draws.size()));\n',
        "GLTF extraction",
    )
    source = replace_once(
        source,
        "  tfrag_from_gltf(mesh_extract_out.tfrag, pc_level.tfrag_trees[0]);\n",
        '  frontier_build_diagnostics::checkpoint("tfrag: conversion begin");\n'
        "  tfrag_from_gltf(mesh_extract_out.tfrag, pc_level.tfrag_trees[0]);\n"
        '  frontier_build_diagnostics::checkpoint("tfrag: conversion end");\n',
        "TFRAG conversion",
    )
    source = replace_once(
        source,
        "    tie_from_gltf(mesh_extract_out.tie, pc_level.tie_trees[0]);\n",
        '    frontier_build_diagnostics::checkpoint("tie: conversion begin");\n'
        "    tie_from_gltf(mesh_extract_out.tie, pc_level.tie_trees[0]);\n"
        '    frontier_build_diagnostics::checkpoint("tie: conversion end");\n',
        "TIE conversion",
    )
    source = replace_once(
        source,
        "  // COLLIDE\n",
        "  // COLLIDE\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "collision: begin | faces=" + std::to_string(mesh_extract_out.collide.faces.size()));\n',
        "collision begin",
    )
    source = replace_once(
        source,
        "    file.collide_hash = construct_collide_hash(mesh_extract_out.collide.faces);\n",
        "    file.collide_hash = construct_collide_hash(mesh_extract_out.collide.faces);\n"
        '    frontier_build_diagnostics::checkpoint("collision: hash construction complete");\n',
        "collision hash complete",
    )
    source = replace_once(
        source,
        "      }\n"
        "    }\n"
        "  }\n"
        "\n"
        "  // Save the GOAL level\n",
        "      }\n"
        "    }\n"
        "  }\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "collision: complete | render_vertices=" +\n'
        "      std::to_string(pc_level.collision.vertices.size()));\n"
        "\n"
        "  // Save the GOAL level\n",
        "collision conversion end",
    )
    source = replace_once(
        source,
        "  auto result = file.save_object_file();\n",
        '  frontier_build_diagnostics::checkpoint("goal-object: serialization begin");\n'
        "  auto result = file.save_object_file();\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "goal-object: serialization end | bytes=" + std::to_string(result.size()));\n',
        "GOAL serialization",
    )
    source = replace_once(
        source,
        "  file_util::write_binary_file(save_path, result.data(), result.size());\n",
        "  file_util::write_binary_file(save_path, result.data(), result.size());\n"
        '  frontier_build_diagnostics::checkpoint("goal-object: file write complete");\n',
        "GOAL file write",
    )
    source = replace_once(
        source,
        "    save_pc_data(file.name, pc_level,\n",
        '    frontier_build_diagnostics::checkpoint("fr3: serialization begin");\n'
        "    save_pc_data(file.name, pc_level,\n",
        "FR3 serialization begin",
    )
    source = replace_once(
        source,
        "                 file_util::get_jak_project_dir() / \"out\" / output_prefix / \"fr3\");\n",
        "                 file_util::get_jak_project_dir() / \"out\" / output_prefix / \"fr3\");\n"
        '    frontier_build_diagnostics::checkpoint("fr3: serialization complete");\n',
        "FR3 serialization end",
    )
    source = replace_once(
        source,
        "  return true;\n}\n}  // namespace jak3\n",
        "  return true;\n"
        "  } catch (...) {\n"
        '    frontier_build_diagnostics::exception("run_build_level");\n'
        "    throw;\n"
        "  }\n"
        "}\n"
        "}  // namespace jak3\n",
        "run_build_level exception boundary",
    )
    return source


def patch_collide(source: str) -> str:
    source = replace_once(
        source,
        '#include "collide.h"\n',
        '#include "collide.h"\n'
        '#include "goalc/build_level/common/FrontierBuildDiagnostics.h"\n',
        "collide include",
    )
    source = replace_once(
        source,
        "CollideHash build_grid_for_main_hash(std::vector<CollideFragment>&& frags) {\n",
        "CollideHash build_grid_for_main_hash(std::vector<CollideFragment>&& frags) {\n"
        '  frontier_build_diagnostics::Scope scope("collision/main_hash");\n'
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "main_hash: begin | fragments=" + std::to_string(frags.size()));\n',
        "main hash entry",
    )
    source = replace_once(
        source,
        "  const math::Vector3f box_size = bbox.box.max - bbox.box.min;\n",
        "  const math::Vector3f box_size = bbox.box.max - bbox.box.min;\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "main_hash: bounds | min=" + bbox.box.min.to_string_aligned() +\n'
        '      " | max=" + bbox.box.max.to_string_aligned() +\n'
        '      " | size=" + box_size.to_string_aligned());\n',
        "main hash bounds",
    )
    source = replace_once(
        source,
        "  const math::Vector3f grid_cell_size(box_size[0] / grid_dimension[0],\n"
        "                                      box_size[1] / grid_dimension[1],\n"
        "                                      box_size[2] / grid_dimension[2]);\n",
        "  const math::Vector3f grid_cell_size(box_size[0] / grid_dimension[0],\n"
        "                                      box_size[1] / grid_dimension[1],\n"
        "                                      box_size[2] / grid_dimension[2]);\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "main_hash: grid | dimensions=" + std::to_string(grid_dimension[0]) + "x" +\n'
        '      std::to_string(grid_dimension[1]) + "x" + std::to_string(grid_dimension[2]) +\n'
        '      " | cell=" + grid_cell_size.to_string_aligned());\n',
        "main hash grid dimensions",
    )
    source = replace_once(
        source,
        '  lg::info("Index data size is {}, deduplicating", debug_intersect_count);\n',
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "main_hash: cell scan complete | intersections=" +\n'
        '      std::to_string(debug_intersect_count));\n'
        '  lg::info("Index data size is {}, deduplicating", debug_intersect_count);\n',
        "main hash cell scan",
    )
    source = replace_once(
        source,
        '  printf("frag find counts: %d %d %d\\n", unique_found, (int)debug_found_flags.size(),\n'
        "         debug_intersect_count);\n",
        '  printf("frag find counts: %d %d %d\\n", unique_found, (int)debug_found_flags.size(),\n'
        "         debug_intersect_count);\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "main_hash: frag coverage complete | found=" + std::to_string(unique_found) +\n'
        '      " | total=" + std::to_string(debug_found_flags.size()) +\n'
        '      " | intersections=" + std::to_string(debug_intersect_count));\n',
        "main hash frag counts",
    )
    source = replace_once(
        source,
        "  result.fragments = std::move(frags);\n",
        "  result.fragments = std::move(frags);\n"
        '  frontier_build_diagnostics::checkpoint("main_hash: fragment vector moved");\n',
        "main hash fragment move",
    )
    source = replace_once(
        source,
        "  return result;\n}\n\n/*!\n * Build a CollideFragment",
        '  frontier_build_diagnostics::checkpoint("main_hash: return");\n'
        "  return result;\n}\n\n/*!\n * Build a CollideFragment",
        "main hash return",
    )
    source = replace_once(
        source,
        "jak3::CollideFragment build_grid_for_frag(const std::vector<jak3::CollideFace>& tris,\n"
        "                                          const Frag& frag) {\n",
        "jak3::CollideFragment build_grid_for_frag(const std::vector<jak3::CollideFace>& tris,\n"
        "                                          const Frag& frag) {\n"
        '  frontier_build_diagnostics::Scope scope("collision/fragment");\n'
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "fragment: begin | triangles=" + std::to_string(frag.tri_indices.size()));\n',
        "fragment entry",
    )
    source = replace_once(
        source,
        "  // build vertex, poly, pat tables:\n",
        "  frontier_build_diagnostics::checkpoint(\n"
        '      "fragment: bounds | min=" + bbox.box.min.to_string_aligned() +\n'
        '      " | max=" + bbox.box.max.to_string_aligned());\n'
        "  // build vertex, poly, pat tables:\n",
        "fragment bounds",
    )
    source = replace_once(
        source,
        "  // grid the box. We can have only 256 cells, so we take a 1x1 grid and split it in half 8 times.\n",
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "fragment: tables built | vertices=" + std::to_string(vertices.size()) +\n'
        '      " | polys=" + std::to_string(polys.size()) + " | pats=" +\n'
        '      std::to_string(pats.size()));\n'
        "  // grid the box. We can have only 256 cells, so we take a 1x1 grid and split it in half 8 times.\n",
        "fragment tables",
    )
    source = replace_once(
        source,
        "  // TODO: could dedup buckets here.\n",
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "fragment: cell scan complete | intersections=" +\n'
        '      std::to_string(debug_intersect_count) +\n'
        '      " | found_triangles=" + std::to_string(unique_found));\n'
        "  // TODO: could dedup buckets here.\n",
        "fragment cell scan",
    )
    source = replace_once(
        source,
        "  result.poly_array = std::move(polys);\n",
        "  result.poly_array = std::move(polys);\n"
        '  frontier_build_diagnostics::checkpoint("fragment: arrays moved");\n',
        "fragment arrays moved",
    )
    source = replace_once(
        source,
        "  return result;\n}\n\nCollideHash construct_collide_hash",
        '  frontier_build_diagnostics::checkpoint("fragment: return");\n'
        "  return result;\n}\n\nCollideHash construct_collide_hash",
        "fragment return",
    )
    source = replace_once(
        source,
        "CollideHash construct_collide_hash(const std::vector<jak3::CollideFace>& tris) {\n"
        "  CollideHash collide_hash;\n\n"
        "  std::vector<Frag> frags = fragment_mesh(tris);\n"
        "  std::vector<CollideFragment> hashed_frags;\n"
        "  for (auto& frag : frags) {\n"
        "    hashed_frags.push_back(build_grid_for_frag(tris, frag));\n"
        "  }\n\n"
        "  // hash tris in frags\n"
        "  // hash frags\n"
        "  // ??\n"
        "  return build_grid_for_main_hash(std::move(hashed_frags));\n"
        "}\n",
        "CollideHash construct_collide_hash(const std::vector<jak3::CollideFace>& tris) {\n"
        '  frontier_build_diagnostics::Scope scope("collision/construct_hash");\n'
        "  CollideHash collide_hash;\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "construct_hash: begin | triangles=" + std::to_string(tris.size()));\n\n'
        "  std::vector<Frag> frags = fragment_mesh(tris);\n"
        '  frontier_build_diagnostics::checkpoint(\n'
        '      "construct_hash: fragments created | count=" + std::to_string(frags.size()));\n'
        "  std::vector<CollideFragment> hashed_frags;\n"
        "  std::size_t frag_index = 0;\n"
        "  for (auto& frag : frags) {\n"
        '    frontier_build_diagnostics::checkpoint(\n'
        '        "construct_hash: fragment begin | index=" + std::to_string(frag_index) +\n'
        '        " | triangles=" + std::to_string(frag.tri_indices.size()));\n'
        "    hashed_frags.push_back(build_grid_for_frag(tris, frag));\n"
        '    frontier_build_diagnostics::checkpoint(\n'
        '        "construct_hash: fragment complete | index=" + std::to_string(frag_index));\n'
        "    ++frag_index;\n"
        "  }\n\n"
        "  // hash tris in frags\n"
        "  // hash frags\n"
        "  // ??\n"
        '  frontier_build_diagnostics::checkpoint("construct_hash: main hash begin");\n'
        "  auto result = build_grid_for_main_hash(std::move(hashed_frags));\n"
        '  frontier_build_diagnostics::checkpoint("construct_hash: main hash complete");\n'
        "  return result;\n"
        "}\n",
        "construct collide hash",
    )
    return source


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_head(project: Path) -> str:
    return subprocess.run(
        ["git", "-C", str(project), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def install(project: Path, check_only: bool) -> None:
    if not HEADER_SOURCE.is_file():
        raise SystemExit(f"Missing diagnostics header in this repository: {HEADER_SOURCE}")
    if not project.is_dir():
        raise SystemExit(f"Mod-base directory does not exist: {project}")
    head = git_head(project)
    if head != PINNED_BASE:
        raise SystemExit(
            f"Unexpected mod-base revision: {head}. This diagnostic patch was audited for "
            f"{PINNED_BASE}; stop rather than patch a different source version."
        )

    build_path = project / BUILD_REL
    collide_path = project / COLLIDE_REL
    header_path = project / HEADER_REL
    manifest_path = project / MANIFEST_NAME
    targets = (build_path, collide_path)
    for path in targets:
        if not path.is_file():
            raise SystemExit(f"Required source file is missing: {path}")
        backup = path.with_name(path.name + BACKUP_SUFFIX)
        if backup.exists():
            raise SystemExit(f"Backup already exists; inspect before proceeding: {backup}")
        if "FrontierBuildDiagnostics.h" in path.read_text(encoding="utf-8"):
            raise SystemExit(f"Diagnostics already appear to be installed in {path}")
    if header_path.exists() or manifest_path.exists():
        raise SystemExit("A diagnostics header or manifest already exists; inspect the checkout manually.")

    patched_build = patch_build_level(build_path.read_text(encoding="utf-8"))
    patched_collide = patch_collide(collide_path.read_text(encoding="utf-8"))
    if check_only:
        print("Preflight passed: both exact source files match the audited patch anchors.")
        print("No files were changed.")
        return

    originals = {build_path: build_path.read_bytes(), collide_path: collide_path.read_bytes()}
    try:
        for path in targets:
            shutil.copy2(path, path.with_name(path.name + BACKUP_SUFFIX))
        shutil.copy2(HEADER_SOURCE, header_path)
        build_path.write_text(patched_build, encoding="utf-8", newline="\n")
        collide_path.write_text(patched_collide, encoding="utf-8", newline="\n")
        manifest = {
            "base_commit": PINNED_BASE,
            "files": {
                str(BUILD_REL): digest(build_path),
                str(COLLIDE_REL): digest(collide_path),
                str(HEADER_REL): digest(header_path),
            },
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    except Exception:
        for path, data in originals.items():
            path.write_bytes(data)
            backup = path.with_name(path.name + BACKUP_SUFFIX)
            if backup.exists():
                backup.unlink()
        if header_path.exists():
            header_path.unlink()
        if manifest_path.exists():
            manifest_path.unlink()
        raise

    print("Temporary Frontier diagnostics installed.")
    print("Backups: build_level.cpp.frontier-diagnostics.bak and collide.cpp.frontier-diagnostics.bak")
    print("Log: log/frontier-diagnostics.log")
    print("Existing common/build_level.cpp changes were not touched.")
    print("Run the normal build once. To remove the instrumentation after debugging, use --remove.")


def remove(project: Path) -> None:
    manifest_path = project / MANIFEST_NAME
    if not manifest_path.is_file():
        raise SystemExit(f"No diagnostics manifest found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("base_commit") != PINNED_BASE:
        raise SystemExit("Manifest base revision does not match the audited source revision.")

    paths = [project / BUILD_REL, project / COLLIDE_REL, project / HEADER_REL]
    for path in paths:
        expected = manifest.get("files", {}).get(str(path.relative_to(project)))
        if not expected or not path.is_file() or digest(path) != expected:
            raise SystemExit(
                f"Refusing to overwrite a file changed after diagnostics installation: {path}"
            )
    for rel in (BUILD_REL, COLLIDE_REL):
        path = project / rel
        backup = path.with_name(path.name + BACKUP_SUFFIX)
        if not backup.is_file():
            raise SystemExit(f"Required original backup is missing: {backup}")

    for rel in (BUILD_REL, COLLIDE_REL):
        path = project / rel
        backup = path.with_name(path.name + BACKUP_SUFFIX)
        shutil.copy2(backup, path)
        backup.unlink()
    (project / HEADER_REL).unlink()
    manifest_path.unlink()
    print("Temporary Frontier diagnostics removed; original C++ files restored from backups.")
    print("The user's separate common/build_level.cpp FR3-directory fix was not touched.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod_base", type=Path, help="Path to forgotten-frontier-mod-base")
    parser.add_argument("--check", action="store_true", help="Validate source anchors without editing files")
    parser.add_argument("--remove", action="store_true", help="Restore original source files from installer backups")
    args = parser.parse_args()
    if args.check and args.remove:
        raise SystemExit("--check and --remove cannot be used together")
    project = args.mod_base.expanduser().resolve()
    if args.remove:
        remove(project)
    else:
        install(project, args.check)


if __name__ == "__main__":
    main()
