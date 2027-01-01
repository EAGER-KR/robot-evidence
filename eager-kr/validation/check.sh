#!/usr/bin/env bash
# Use a Python environment with .[validation] already installed.
set -eu
cd "$(dirname "$0")/.."
python -m unittest discover -s tests -v
python examples/review.py
python examples/hidden_loss.py
python examples/exchange.py
python validation/theory.py
python validation/study4.py
(cd .. && node verify.cjs)
