FIX_REQUIRED

1. **Blocking. Importing the library can disable bytecode for the whole process.** On Windows/Python 3.13, I verified that importing `refute` with `sys.argv == ["analysis.py", "demo"]` sets `PYTHONDONTWRITEBYTECODE=1`. The detector also fires for `refute --version demo`, although the eager version option exits before the demo runs. The documented demo invocations reach the guard before the CLI imports, and ordinary spawned workers inherit the setting. Plain `refute --version` takes its existing path. [src/refute/__init__.py:10](C:/Projetos/refute/.cache/v0520dt/codex-co/src/refute/__init__.py:10) · [pyproject.toml:41](C:/Projetos/refute/.cache/v0520dt/codex-co/pyproject.toml:41)

   Replace lines 10–22 with the following and change the console entry point to `refute = "refute:main"`. Keep the guard in `demo_command` for explicit in-process calls.

   ```python
   def _runs_demo(args: list[str]) -> bool:
       return args[:1] == ["demo"] or args[:2] == ["--", "demo"]


   def _disable_demo_bytecode() -> None:
       _sys.dont_write_bytecode = True
       _os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


   def main() -> None:
       if _runs_demo(_sys.argv[1:]):
           _disable_demo_bytecode()
       from refute.cli import main as cli_main

       cli_main()


   if (
       _sys.argv[:1] == ["-m"]
       and _sys.orig_argv[-len(_sys.argv) - 1:][:2] == ["-m", "refute.cli"]
       and _runs_demo(_sys.argv[1:])
   ):
       _disable_demo_bytecode()
   ```

2. **Blocking. The regression test skips the installed launcher and can skip worker coverage.** The fresh prefixes and `runpy` baseline explain the reported parent failure. Subtraction can mask writes to paths present in the baseline, so each invocation needs its own startup baseline. The current suffix exception also rejects the package’s own `.opt-1.pyc` if `PYTHONOPTIMIZE=1` is inherited. I found no platform-specific failure in the module baseline for the ordinary CI environment. I did not rerun the write-producing test. [tests/test_demo.py:68](C:/Projetos/refute/.cache/v0520dt/codex-co/tests/test_demo.py:68)

   Parameterize the existing test with `@pytest.mark.parametrize("console", [False, True], ids=["module", "console"])`. Add `console` and `monkeypatch` to its arguments and use these replacements for command selection and the cache assertion. Add imports for `importlib.util`, `sysconfig`, and `Path`.

   ```python
   launcher = Path(sysconfig.get_path("scripts")) / (
       "refute.exe" if os.name == "nt" else "refute"
   )
   command = [str(launcher)] if console else [sys.executable, "-m", "refute.cli"]
   startup = "pass" if console else "import runpy, importlib.util, importlib.machinery"
   base["REFUTE_WORKERS"] = "2"
   base.pop("PYTHONOPTIMIZE", None)
   ```

   Use `[sys.executable, "-c", startup]` for the baseline and `[*command, "demo", "--out", str(tmp_path / "o")]` for the demo. Replace lines 106–108 with:

   ```python
   with monkeypatch.context() as patch:
       patch.setattr(sys, "pycache_prefix", str(pyc))
       own = Path(importlib.util.cache_from_source(sys.modules["refute"].__file__))
   extra = _pyc_written(pyc) - _pyc_written(pyc0) - {own.relative_to(pyc).as_posix()}
   assert not extra, sorted(extra)
   ```

   Replace the detector-only test with a subprocess regression using `[sys.executable, "-B", "-c", "import os; import refute; assert 'PYTHONDONTWRITEBYTECODE' not in os.environ", "demo"]`, with that environment variable removed from the child’s environment.

3. **Blocking. The release notes and changelog promise more than the fix guarantees.** CPython can cache startup modules and compile and cache `refute/__init__.py` before executing its code. Pip can skip precompilation. `-B` covers startup and is propagated to spawned workers, including when interpreter flags such as `-I` make workers ignore `PYTHON*` environment variables. Replace the bytecode bullet in both files with the text below once the launcher test is in place. [docs/releases/v0.5.20.md:39](C:/Projetos/refute/.cache/v0520dt/codex-co/docs/releases/v0.5.20.md:39) · [CHANGELOG.md:11](C:/Projetos/refute/.cache/v0520dt/codex-co/CHANGELOG.md:11)

   > For the documented demo invocations, Refute disables bytecode writes before importing the CLI and its dependencies, and spawned workers inherit the setting. CPython may cache startup modules and `refute/__init__.py` before Refute runs. Use `python -B -m refute.cli demo` to suppress those writes too. The regression test checks both entry points against their interpreter startup baselines.

4. **Non-blocking. Three release-note details need precision.** Add backticks around `REFUTED` on lines 50 and 53 to quote the ROADMAP source literally. The other five labels match. On line 38, replace “and the class compared with a committed expectation file” with “and, at the default seed, the class compared with a committed expectation file”. On line 42, replace “nothing calls it, and its measurement was not run” with “production code has no caller for `f1_c5`; its planned real-data measurement was not run”. The equivalence tests call the port. [docs/releases/v0.5.20.md:38](C:/Projetos/refute/.cache/v0520dt/codex-co/docs/releases/v0.5.20.md:38)

5. **Non-blocking. Zenodo’s data-license links point to the old release.** The `notes` field says “this release” but links to v0.5.0. Replace every `/blob/v0.5.0/` in that field with `/blob/v0.5.20/`. The referenced files exist at the proposed commit. [ .zenodo.json:38](C:/Projetos/refute/.cache/v0520dt/codex-co/.zenodo.json:38)

The version fields, previous version DOI, and project-only lockfile change match the v0.5.12 precedent. The README status matches ROADMAP, and the generator’s read-only check passed. The notes cover the package changes since v0.5.12, including the adapter guard, the paused #224, and the carried TESS limits. The proposed public release body names no paper and contains neither prohibited term. No files were written and no network was used.

