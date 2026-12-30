# Model code excerpts

These definitions preserve the names and arithmetic of the original experiments. They depend on the training environment and cannot run independently. The [source map](../docs/sources.json) records source hashes, line ranges and excerpt hashes.

| File | Entry point | Purpose |
|:---|:---|:---|
| [scores.py](scores.py) | `basic`, `views` | Internal U0 readout and Bag weights |
| [oof.py](oof.py) | `extra` | Wide readout used in Bag |
| [deep.py](deep.py) | `Joint`, `loss`, `deploy` | Multi-task head, training objective and two-model average |
| [decision.py](decision.py) | `order`, `decide` | v2 candidate order and fallback to U0 |
| [judge.py](judge.py) | `pack`, `level` | Sorting, masked values and rank conversion |

The [method](../docs/method.md) describes the subsequent v2.1 comparison. For a runnable example, [replay the two strands](../docs/reproduce.md) using synthetic model outputs.

The v2 environment used Python 3.12.14, NumPy 2.4.0, PyTorch 2.10.0+cu128, SciPy 1.17.0, pandas 2.3.3 and scikit-learn 1.8.0. The excerpts omit imports, the model factory, checkpoint loading and job control. The [reference tools](../README.md) use the standard library.
