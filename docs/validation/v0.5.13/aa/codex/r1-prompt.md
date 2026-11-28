# Codex review, one round: a launcher version and four tools for D1, D2 and block AA (#218)

You are a read-only reviewer. You must not edit any file and must not run anything that writes or
that uses the network. Do not open `K:\Meu Drive\Pessoal\Segurança`. Do not open
`C:\Projetos\refute\.cache\vm\ssh` or `C:\Projetos\refute\.cache\vm\gnupg`.

**The context.** The maintainer approved amendment 5b (`docs/plans/v0.5.13-charter-amendment-5b-download-ceiling.md`:
download ceiling 6 GB) and asked for:
- D2: a read-only check of Zenodo's public API for record 23905113 (the description contains the
  dated note in `.cache/v0513/x2/corrected-zenodo-note.md`, "34 files" and "b68ec4ff"; the record
  has one file);
- AA2: D0's CSV (`.cache/v0513/vm-pre-d1-hashes.csv`) against the two Drive manifests
  (`K:\Meu Drive\Pessoal\Projetos\refute\vm-decommission-2026-11-27\manifest.tsv`, programdata rows,
  and `manifest-admin-copy.tsv`), by path and SHA-256; problems 0 required;
- AA3: archive D0's CSV on the Drive with a manifest, check A4's CSV there; then delete by literal
  path `.cache\vm\media`, `.cache\vm\evidence`, the scripts and JSON files at the top of
  `.cache\vm`, and `.cache\v0513\vm-admin-copy`, listing before and checking after. Never delete
  `.cache\vm\ssh` or `.cache\vm\gnupg`. Nothing outside the project.

**Read** (all in `C:\Projetos\refute\docs\validation\v0.5.13\`):
- `tools/launch_v5.py` (new; wraps `tools/launch_v4.py`, which wraps `launch_v2.py` and `launch_v1.py`);
- `tools/zenodo_record_check.py` and `units/zenodo-check.json`;
- `tools/vm_d0_compare.py` and `units/vm-d0-compare.json`;
- `tools/vm_d0_archive.py` and `units/vm-d0-archive.json`;
- `tools/vm_cleanup.py` and `units/vm-cleanup.json`;
- the record folder `vm-archive/` (manifests, summaries) and the tools that wrote it
  (`tools/vm_archive.py`, `tools/vm_archive_admin.py`).

**Questions:**
1. `launch_v5.py`: does it raise only the download ceiling to 6 GB and add only the `zenodo`
   network kind, with the `before` entry naming it and its SHA-256, and nothing else changed?
2. `vm_cleanup.py`: can it delete anything other than the literal targets, or anything at all when
   a check fails? Can it touch `ssh` or `gnupg`? Is the archive check sound (a file whose bytes are
   not on the Drive must block the deletion)? Any Windows pitfall (junctions, read-only files,
   long paths)?
3. `vm_d0_compare.py`: is the path mapping right against the manifests and the CSV, and are the
   checks complete (both directions, every hash column, the Drive copies)?
4. `vm_d0_archive.py`: does it avoid editing any existing manifest or record, and is its gate on
   AA2 sound?
5. `zenodo_record_check.py`: is the note comparison sound (HTML stripped, entities unescaped,
   whitespace collapsed)? Any risk to secrets?

**Answer:**
- one verdict: `SURVIVED`, `WEAKENED` or `REFUTED`;
- then the findings, numbered, each with file and line, the evidence, and the exact fix.

Short.
