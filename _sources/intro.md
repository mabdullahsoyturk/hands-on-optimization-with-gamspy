# Hands-On Mathematical Optimization with GAMSPy

Welcome to a [GAMSPy](https://gamspy.readthedocs.io/) edition of the companion notebooks for the book _[Hands-On Mathematical Optimization with Python](https://www.cambridge.org/highereducation/books/hands-on-mathematical-optimization-with-python/F15ABA8AF886E7E6F7444151F40683A1#overview)_ by Krzysztof Postek, Alessandro Zocca, Joaquim Gromicho and Jeffrey Kantor, published by Cambridge University Press.

The [original companion notebooks](https://mobook.github.io/MO-book/intro.html) implement every example with Pyomo. This website follows them chapter by chapter, notebook by notebook, and implements the same models with GAMSPy. The problem descriptions, mathematical formulations, data and discussions are those of the original notebooks, adapted wherever they explain a feature of the modeling language. This adaptation is not affiliated with the book's authors or publisher; please refer to the [original website](https://mobook.github.io/MO-book/) and the book for the authoritative text.

The goals of these notebooks are to:

- Provide a foundation for hands-on learning of mathematical optimization,
- Demonstrate the tools and concepts of optimization with practical examples,
- Help readers to develop the practical skills needed to build models and solve problems using state-of-the-art modeling languages and solvers.

## Getting started

These notebooks use **GAMSPy** to describe optimization models and a **solver** to compute their solutions. GAMSPy combines the model generation engine of [GAMS](https://www.gams.com/) with Python: sets, parameters, variables and equations are Python objects, and models are written in an algebraic, index-based notation close to the mathematics. HiGHS is the open-source solver used in most linear and mixed-integer linear examples; nonlinear and conic examples use IPOPT, CONOPT, CPLEX or SCIP.

You can work locally in Jupyter or in Google Colab. To install GAMSPy and the HiGHS solver from a notebook code cell, run:

```ipython
%pip install gamspy
!gamspy install solver highs
```

From a terminal, use `python -m pip install gamspy` and `gamspy install solver highs` instead.

GAMSPy comes with a free license that limits the size of the models it can solve. All the small examples run with it; some larger instances in later chapters need a full or academic license. Follow each notebook's preamble for additional packages or solvers. The [Solvers used in this book](notebooks/appendix/installing-gamspy-and-solvers.ipynb) appendix explains solver choices, licensing and Colab setup.

Start your journey with the [first chapter](notebooks/01/01.00.md)!

## About the original book and notebooks

The book and the original Pyomo notebooks are the work of a group of researchers and educators who came together with a common purpose of developing materials for use in their classroom teaching:

- Krzysztof Postek, Boston Consulting Group (formerly TU Delft)
- Alessandro Zocca, VU Amsterdam
- Joaquim Gromicho, University of Amsterdam
- Jeffrey Kantor, University of Notre Dame

The original notebooks are available at [mobook.github.io/MO-book](https://mobook.github.io/MO-book/) and distributed under the [MIT License](https://github.com/mobook/MO-book/blob/main/LICENSE), as is this adaptation.

## Citation

Please cite the book when using these notebooks:

```bibtex
@book{PZGK2025book,
  author = {Postek, Krzysztof and
            Zocca, Alessandro and
            Gromicho, Joaquim A. S. and
            Kantor, Jeffrey C.},
  title = {{Hands-On Mathematical Optimization with Python}},
  year = {2025},
  publisher = {Cambridge University Press},
  address = {Cambridge},
  doi = {10.1017/9781009493512}
}
```
