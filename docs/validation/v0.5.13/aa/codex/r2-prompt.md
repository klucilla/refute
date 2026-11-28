# Codex review, round 2 (same thread): the fixes of your five findings

Same rules: read-only, no network, no writes. Do not open `K:\Meu Drive\Pessoal\Segurança`,
`C:\Projetos\refute\.cache\vm\ssh` or `C:\Projetos\refute\.cache\vm\gnupg`.

Your round 1 gave `REFUTED` with five findings. The files were revised (not yet committed or run):
1. `tools/launch_v5.py`: the extra `download_ceiling_bytes` field is removed.
2. `tools/vm_cleanup.py`: rewritten. It requires AA3's recorded archive (`vm-archive/summary-d0.json`,
   problems 0, D0's hash now) and checks both CSVs on the Drive; it validates `.cache`, `.cache/vm`,
   `.cache/v0513` and every target with `lstat` and `realpath`; it walks with `os.scandir` without
   following links and stops on a reparse point, a non-file non-folder entry, an enumeration error or
   a path of 240 characters or more; it never enters `ssh` or `gnupg` (it checks their names in the
   parent's listing); it deletes only the checked inventory (files, then folders deepest first with
   `os.rmdir`), clears read-only on files, and records the final verification even after a partial
   failure. The exception is `CheckError`.
3. `tools/vm_d0_compare.py`: duplicate manifest rows are rejected; paths are compared casefolded on
   both sides; the CSV is parsed and hashed from the same bytes.
4. `tools/vm_d0_archive.py`: the gate checks AA2's schema, 7 D0 rows, 7 compared rows, problems 0 and
   D0's current SHA-256; A4 is checked before any write; every file is created exclusively (`xb`);
   the summary is written only after every copy and manifest is read back and matches.
5. `tools/zenodo_record_check.py`: the record id is fixed to 23905113 and checked in the response;
   the note must be non-empty; the text is extracted with `html.parser` (inline tags joined, block
   tags separated); no redirect is followed; errors record only the exception type (and the HTTP
   status); exit 1 if any check fails. The note file's SHA-256 is recorded by the meter
   (`extra_files_sha256`) and printed; it is not pinned in the code, because no hash may be typed
   (the maintainer's rule P4).

**Answer:** one verdict (`SURVIVED`, `WEAKENED` or `REFUTED`), then only the remaining findings,
each with file, line and the exact fix. Short.
