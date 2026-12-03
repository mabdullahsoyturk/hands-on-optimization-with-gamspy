# Hands-On Mathematical Optimization with GAMSPy

GAMSPy versions of the companion notebooks for the book *Hands-On Mathematical
Optimization with Python* (Postek, Zocca, Gromicho and Kantor, Cambridge
University Press, 2025). The [original notebooks](https://mobook.github.io/MO-book/)
([source](https://github.com/mobook/MO-book)) use Pyomo; this repository keeps
their structure, text, data and results, and implements every model with
[GAMSPy](https://gamspy.readthedocs.io/).

This adaptation is not affiliated with the book's authors or publisher.

## Setup

```sh
uv sync
uv run gamspy install solver highs ipopt scip --use-uv
```

`gamspy` ships with CONOPT and CPLEX; the second command registers the add-on
solvers used in the notebooks. Models above the size limits of the free GAMSPy
license need a full or academic license (`gamspy install license <access code>`).

## Usage

```sh
uv run jupyter lab            # open the notebooks
uv run pytest                 # execute every notebook (nbmake)
uv run ruff check notebooks   # lint
uv run jupyter-book build .   # build the website into _build/html
```

The website publishes the saved notebook outputs and does not execute the
notebooks. To update a notebook and its outputs, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

The notebooks are distributed under the [MIT License](LICENSE), as are the
original MO-book notebooks they are adapted from.
