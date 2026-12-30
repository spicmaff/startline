# Historical implementation notes

[Method](../docs/method.md) · [SHA-256 source map](../docs/sources.json) · [Reference tools](../README.md)

These are selected definitions from the project source. Each excerpt
was parsed as Python and compared with its original file after checking
the file against the corresponding release manifest. Leading imports,
host orchestration, checkpoint access and unrelated branches are omitted.
The snippets preserve the original identifiers for comparison. They
are archival material and are outside the installed reference package.

| File | What to look for |
|:---|:---|
| [Readouts](scores.py) | The depth, CNN and wide weights in the Bag branch of `views` |
| [Wide head](oof.py) | The definition of the wide component in `extra` |
| [Deep](deep.py) | The project-specific head, loss and the two-output average in `deploy` |
| [Decision](decision.py) | The v2 comparison order and the fallback to U0 |
| [Ranking](judge.py) | The original sign and tie ordering, including masked values |

The history spans three stages. The earlier training code defined the
base architecture and sampling. The v2 comparison selected a recipe for
each assembly. The v2.1 review reconsidered oyster and shark with the
already fitted models. The complete comparison rule is in the
[technical appendix](../docs/method.md).

The recorded v2 environment used Python 3.12.14, NumPy 2.4.0, PyTorch
2.10.0+cu128, SciPy 1.17.0, pandas 2.3.3 and scikit-learn 1.8.0. These
versions document the historical environment. The reference commands
use the Python standard library alone.

The original runtime supplied globals such as `np`, `torch`, `nn`,
`fn`, `K`, `J` and the model factory. No example imports this folder.
No numerical equivalence claim is made for retraining or GPU inference.
See [NOTICE](../NOTICE.md) for the external backbone and scoring code.
