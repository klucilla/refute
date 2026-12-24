# The demo, step by step (no astronomy or Python needed)

When a planet passes in front of its star, the star looks a little dimmer. Other things can cause the
same dip: two stars that eclipse each other, a neighbouring star, or plain noise. Refute asks questions
that try to rule the planet out.

`refute demo` does this on five stars made by the computer, so the right answer is known:

| Star | Name in the demo | What is hidden in it | Expected answer |
|---|---|---|---|
| 1 | `planet` | a planet | `SURVIVED` |
| 2 | `eb_secondary` | two stars, given away by a second, smaller dip | `REFUTED` |
| 3 | `eb_odd_even` | two stars, given away by dips of unequal depth | `REFUTED` |
| 4 | `blend` | a neighbouring star that dims | `REFUTED` |
| 5 | `noise` | only noise and a slow trend | `INCONCLUSIVE` (nothing to decide) |

It then writes four web pages that tell what happened, in pictures. You open them in your browser like
any file; they need no internet and load nothing. This is one scene of star 2:

![The tests attack, one by one. Five of the six tests in view held. The test named "A second dip halfway?" broke](assets/demo-tests.png)

> **What the pages are not.** They are not a verdict on any real star, and Refute's method is not
> validated. The demo uses an earlier set of tests. In the current set, the test for a second dip
> only warns, so by itself it would not refute star 2.

**Installed Refute with pip?** The version on PyPI (0.5.20) has `refute demo` too, but it writes only an
older report, in English, without the animation. Follow the steps below to get the pages described here.

Refute's own tests run on Windows and Linux. Nobody has tried these steps on a Mac yet, so please
[tell us](https://github.com/klucilla/refute/issues) if one fails.

## 1. Install uv (once, needs internet)

[uv](https://docs.astral.sh/uv/) installs the right Python and everything else for you. Open a
terminal (on Windows: the Start menu, type "PowerShell"; on a Mac: the Terminal app).

Already have uv? Type `uv --version`. It must say 0.12.24, because uv stops with an error at any other version.
If it says something else, run the line below for your system.

On Windows:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/0.12.24/install.ps1 | iex"
```

On a Mac or Linux:

```bash
curl -LsSf https://astral.sh/uv/0.12.24/install.sh | sh
```

Close the terminal and open a new one, so it finds `uv`.

## 2. Get Refute (once, needs internet)

Download [this ZIP file](https://github.com/klucilla/refute/archive/refs/heads/main.zip) into
your Downloads folder and unzip it there. Inside you will find a folder named `refute-main`; the
right one is the folder that holds the file `uv.lock`. (On Windows, "Extract All" may put it one
level deeper: `Downloads\refute-main\refute-main`.)

If you use git instead: `git clone https://github.com/klucilla/refute.git` (the folder is then
`refute`).

## 3. Go into that folder

In the terminal, type `cd`, a space, and the folder's full path. For a ZIP unzipped in Downloads, on
Windows (add `\refute-main` before the last quote if the folder is one level deeper, see above):

```powershell
cd "$HOME\Downloads\refute-main"
```

On a Mac or Linux:

```bash
cd ~/Downloads/refute-main
```

If your path has spaces, keep it inside quotes, as in the Windows line. Check that you are in the
right place: `ls` must list `uv.lock`.

## 4. Install, once (needs internet)

```bash
uv sync --frozen
```

This downloads and installs Refute with the dependencies that `uv.lock` pins (about 100
packages); building Refute itself may also download its build tool. It is the last step that uses
the internet: after it, running the demo and opening the pages work offline.

## 5. Run the demo (offline)

```bash
uv run --offline --no-sync refute demo
```

`--offline --no-sync` makes uv use what step 4 installed and download nothing. The demo itself
took about 21 seconds on our Windows test computer (installation not included); a slower computer
takes longer. Near the end, look for the line `DEMO OK: 5 of 5 classes as expected`. The lines after it
say where the pages are.

The demo refuses to write into a folder that is not empty. To run it again, give a new folder:
`uv run --offline --no-sync refute demo --out refute-demo-2`.

## 6. Open the pages

The demo writes a new folder, `refute-demo`, inside the one you are in. Open it and double-click
a page:

| Page | Language | What it shows |
|---|---|---|
| `refute-demo/animation.html` | English | the story in six scenes, one star at a time |
| `refute-demo/animation.pt-BR.html` | Portuguese (Brazil) | the same six scenes |
| `refute-demo/report.html` | English | every scenario's summary, each test's result and the plots, on one page |
| `refute-demo/report.pt-BR.html` | Portuguese (Brazil) | the same report |

On the animation, **Pause** (which becomes **Continue**), **Next scene** and **Restart** move
through the scenes, and **Scenario** chooses one of the five stars (on the Portuguese page:
**Pausar** and **Continuar**, **Próxima cena**, **Recomeçar** and **Cenário**). The six scenes:

1. **The star.** Its brightness, measured over time.
2. **The light that dims.** Where the search code finds the light dropping.
3. **The guess, written before the tests.** "AI proposes": here the proposer is the search
   code (no AI agent runs). This demo locks nothing, so the vault is drawn open and empty.
4. **The tests attack, one by one.** Each test is a shield with a plain question, such as "Two
   stars dancing?" or "Did the camera blink?". It lights up **held** or **broke**, or says
   **could not decide** (`INCONCLUSIVE`), which never counts as held; a test that examined no
   data always ends there. A test the code did not run (there was no candidate to attack) is
   marked **not run**.
5. **The curtain of hidden data.** One observing year at a time stays hidden. From the other
   years the code tries to predict where the dips should fall in it, and it looks behind the
   curtain only if its checks pass. Then it removes the slow trend of that year once, and measures
   only the predicted places, the bands around them and some control places. If the checks do not
   pass, it never looks (for the noise-only star it stops before predicting anything).
6. **The seal.** The class the test code gave (`SURVIVED`, `REFUTED`, `WEAKENED` or
   `INCONCLUSIVE`; in Portuguese SOBREVIVEU, REFUTADO, ENFRAQUECIDO or INCONCLUSIVO), compared
   with the class written in advance in `expected.json`.

Every result on the pages (each test's status and coverage, each class and its reason) is read
from `refute-demo/run.json`, which the same run wrote; the drawings and the scene numbers are only
presentation. A closed "Technical details" section on each page holds the plan, the seed, the
expectation check and each class's reason as the code writes it (on the animation, also the run's
list of events).

## The small print

The output is `exploratory`, and Refute's methods are not validated (`method_status: not_validated`).
Every star is synthetic. The classes that the default run should give are written in advance in
`expected.json`, and the demo checks its classes against that file. The tests run with `fast_plan_dict()`,
the fast plan of Refute's own test suite, **not a v0.5-line battery**: the demo does not use the rule on
power that the [README](../README.md) describes. It locks nothing. Each page repeats these labels.
