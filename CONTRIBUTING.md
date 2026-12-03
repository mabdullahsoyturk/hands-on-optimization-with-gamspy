# Contributing and porting conventions

This repository adapts the companion notebooks of *Hands-On Mathematical
Optimization with Python* ([website](https://mobook.github.io/MO-book/),
[source](https://github.com/mobook/MO-book)) from Pyomo to
[GAMSPy](https://gamspy.readthedocs.io/). The original source is expected in a
sibling folder, `../MO-book`.

## Goal

Each notebook here is a faithful GAMSPy translation of the notebook with the same
path in MO-book. Readers who know the original should find the same title,
sections, mathematics, data, figures and results. Only what is specific to
Pyomo changes: code, Pyomo-specific explanations, solver choices and links.
A notebook that does not use Pyomo, such as
`notebooks/04/09-shortest-path-road-networks.ipynb`, is kept as in MO-book.

## Workflow for one notebook

1. Read the original, e.g. as a percent script:
   `uv run jupytext --to py:percent --output - ../MO-book/notebooks/02/01-bim.ipynb`
   (saved outputs: read the `.ipynb` JSON directly).
2. Write the GAMSPy version as a jupytext percent script in
   `.work/<chapter>/<name>.py` (`.work/` is not tracked; the notebooks are the
   source of truth). To change an existing notebook, export it first:
   `uv run jupytext --to py:percent notebooks/02/01-bim.ipynb -o .work/02/01-bim.py`.
   See `notebooks/01/02-production-planning-basic.ipynb` for the reference style.
3. Build, execute and sanitize the notebook:
   `uv run python tools/py2nb.py .work/02/01-bim.py notebooks/02/01-bim.ipynb`
   The script fails if a cell raises an error. It runs the notebook from its own
   folder, so relative data paths work as in MO-book.
4. Lint: `uv run ruff check --fix <nb>` and `uv run ruff format <nb>`.
   If formatting changed code, that is fine: no need to re-execute.
5. Compare the results (objective values, key tables and plots) with the saved
   outputs of the original notebook. Differences must be explained by the model
   (e.g. alternative optima) and mentioned in the text where a reader would notice them.

Run the tools through `uv run`, which uses the project environment; set it up as
described in the [README](README.md#setup). Add a dependency that a notebook needs
with `uv add <package>`, so that `pyproject.toml` and `uv.lock` stay in sync.

## Notebook text

- Keep the title (`# N.M Title`), headings, anchors (`<a name=...>`), math, data
  descriptions and narrative. Replace "Pyomo" by "GAMSPy" where it refers to the
  implementation, and rewrite explanations of Pyomo features (decorators,
  `ConcreteModel`, blocks, `Suffix`, GDP transformations, `pprint`, ...) in terms of
  the GAMSPy feature that does the same job. Do not add commentary about the porting.
- Index entries: `{index} single: Pyomo; X` becomes `{index} single: GAMSPy; X`
  with GAMSPy vocabulary (sets, parameters, variables, equations, `Sum`, `Alias`,
  `where`, `lag`, ...). Solver entries follow the solver actually used.
- Links to Pyomo documentation become links to the GAMSPy documentation. Only
  use pages that exist. The user guide lives at
  `https://gamspy.readthedocs.io/en/latest/user/...`, e.g. `basics/set.html`,
  `basics/parameter.html`, `basics/variable.html`, `basics/equation.html`,
  `basics/model.html`, `basics/expression_and_indexing.html`,
  `basics/alias.html`, `basics/lag_lead.html`, `basics/card_ord.html`,
  `advanced/formulations.html`, `advanced/frozen_model.html`,
  `advanced/control_flow.html`, `installation.html`; the API reference at
  `https://gamspy.readthedocs.io/en/latest/reference/index.html`. The docs sources
  are in `../gamspy/docs` if you need to check a page.
- Links to other notebooks keep their relative paths. The appendix notebooks are
  renamed: `installing-pyomo-and-solvers.ipynb` → `installing-gamspy-and-solvers.ipynb`,
  `pyomo-style-guide-update.ipynb` → `gamspy-style-guide.ipynb`,
  `functional-programming-pyomo.ipynb` → `functional-programming-gamspy.ipynb`.
- Data URLs pointing to the MO-book GitHub repository stay as they are.

## Preamble

Every notebook with a model starts with this cell (adapt the solver list):

```python
import sys

if "google.colab" in sys.modules:
    %pip install gamspy >/dev/null 2>/dev/null
    !gamspy install solver highs >/dev/null 2>/dev/null

SOLVER = "highs"
```

In the percent script, write the magic lines commented (`    # %pip install ...`,
`    # !gamspy install ...`); `tools/py2nb.py` uncomments them. Keep the
preamble's explanatory markdown short and link to the solver appendix. Use
`SOLVER_LO`, `SOLVER_NLO`, ... if a notebook needs several solvers, as the
original does.

## Solvers

| Original (Pyomo)               | GAMSPy (`solver=`)                                                 |
| ------------------------------ | ------------------------------------------------------------------ |
| `appsi_highs`, `cbc`, `glpk`   | `"highs"`                                                          |
| `ipopt`                        | `"ipopt"`                                                          |
| `mosek_direct` (convex QP/SOCP)| `"cplex"` for convex QP/QCP/SOCP (MIQCP too), or `"ipopt"`/`"conopt"` |
| `mosek_direct` (exponential/power cones, log, entropy) | `"ipopt"` or `"conopt"` with the nonlinear functions written directly |
| `scip_direct`, `couenne`, `bonmin` | `"scip"` (global MINLP)                                        |
| `gurobi`, `gurobi_persistent`  | `"highs"` or `"cplex"`                                             |

All of these are installed and licensed locally. CONOPT and CPLEX ship with
`gamspy`; HiGHS, IPOPT, SCIP and KNITRO are add-ons (`gamspy install solver ...`).
MOSEK, Gurobi, XPRESS and BARON are **not** licensed here. When the original
uses a conic solver, explain briefly in the text how the cone is handled in GAMSPy
(e.g. a second-order cone written as the quadratic constraint
`Sum(i, x[i]**2) <= t**2` with `t >= 0`, which CPLEX recognizes as a cone).

## GAMSPy idioms

- One `gp.Container()` per model. Model-building functions that return a model
  (as the original's `def model(...)` functions do) create their own container
  and return the `gp.Model`; keep handles to the variables you need for reporting,
  e.g. by returning them as well or with `m["x"]`.
- `pyo.Set`/`RangeSet` → `gp.Set(m, "I", records=...)`. Set elements are
  **strings**; convert with `int(...)` when you need numbers in Python. Use
  `gp.Alias` for a second index over the same set, `gp.Ord`/`gp.Card` for
  positions and sizes, `t.lag(1)`, `t.lead(1)`, `t.first`, `t.last` for time.
- `pyo.Param` → `gp.Parameter(m, "p", domain=[i, j], records=...)` from a pandas
  DataFrame in long format, a NumPy array or a list of tuples. Scalars can stay
  Python numbers, unless they change between solves: then use a scalar
  `gp.Parameter` and assign `p.setRecords(value)`.
- `pyo.Var` → `gp.Variable(m, "x", type="positive"|"binary"|"integer"|"free", domain=...)`;
  bounds via `x.lo[...]`, `x.up[...]`, fixing via `x.fx[...]`.
- `pyo.Constraint` → `gp.Equation(m, "name", domain=...)` and
  `eq[i] = lhs <= rhs`; conditions with `.where[...]`, e.g.
  `eq[i].where[cap[i] > 0] = ...`. Sums: `gp.Sum(i, expr)`,
  `gp.Sum(arcs[i, j], x[i, j])`. Use `definition=` for one-line scalar equations.
- `pyo.Expression` → a Python variable holding the GAMSPy expression; a
  `gp.Variable` with a defining equation if its value must be reported per index.
- `pyo.Objective` → `objective=` and `sense=` of `gp.Model`. Always give
  `problem=` explicitly (`"LP"`, `"MIP"`, `"NLP"`, `"QCP"`, `"MIQCP"`, `"MINLP"`, `"DNLP"`).
- Pass an explicit list of equations to `gp.Model` whenever the container holds
  equations of more than one model; `m.getEquations()` is fine otherwise.
- GDP (`pyomo.gdp` `Disjunct`/`Disjunction`) → binary variables plus
  `gp.formulations.indicator(b, 1, expr, big_m=...)` or explicit big-M equations
  written out. State the big-M values and why they are valid. Explain the
  reformulation in the text where the original explains the GDP construct. HiGHS
  does not support SOS1, so always pass `big_m` (or write equations) when using HiGHS.
  Always index the binary explicitly, e.g. `indicator(b[i, j], 1, x[i] <= y[j])`:
  with a bare `b` and an alias-indexed constraint the generated equations use the
  wrong index without any error.
- Duals (`model.dual[c]`) → `eq.m`/`eq.records["marginal"]`; reduced costs →
  `x.m`. Sign conventions follow GAMS: check signs against the original results.
- Re-solving with changed data: change parameter records or variable bounds and
  call `solve()` again. For many repeated solves of the same model use a frozen
  model (`model.freeze(modifiables=[...])`, see `advanced/frozen_model.html`).
  By default a record missing from an update falls back to the value the
  parameter had when the model was frozen, and `setRecords` drops zeros from
  DataFrames. When updated data can be zero, solve with
  `freeze_options=gp.FreezeOptions(update_type="0")` so missing records mean zero.
- Results: `model.objective_value`, `x.toValue()` (scalar), `x.toDict()`,
  `x.pivot()`, `x.records` (DataFrame with `level`, `marginal`, ...),
  `x.l[...]`, `expr.toValue()` for scalar expressions.
- Status: check `model.status` after each solve, e.g.
  `assert model.status == gp.ModelStatus.OptimalGlobal` (LP/MIP/convex),
  `gp.ModelStatus.OptimalLocal` (NLP), `gp.ModelStatus.Integer` (MIP stopped at
  a limit). Where the original uses `tee=True`, pass `output=sys.stdout`.
- Options: `solve(solver=SOLVER, options=gp.Options(time_limit=60, relative_optimality_gap=0))`,
  solver-specific options via `solver_options={...}`.
- Never display a `Container` object or print local paths: outputs are published.

## Runtime

Each notebook should run in a few minutes. Where the original runs long
experiments (many solves, large instances), keep the experiment but reduce its
size if needed, and say so in the text.

## Website

The website is built with Jupyter Book from the saved notebook outputs:

```sh
uv run jupyter-book build .
```

Use sentence case for chapter and notebook titles, keep numbered titles in the
form `N.M Title`, and use `Extra material: Title` for unnumbered bonus notebooks.
