# EAGER release record

| Source version | What can be reproduced |
|---|---|
| [0.1.0](https://github.com/EAGER-KR/robot-evidence/tree/6cf0a01bff9dd2619b3dd572764348cd4b248d7c/eager-kr) | Implementation evaluated in the paper. The original replay and timing archives remain private. |
| [0.1.1](https://github.com/EAGER-KR/robot-evidence/tree/78452f2841db01f81dd4b26ace400e94f542e5f2/eager-kr) | Review snapshots and public reconstruction of the synthetic exchange grid. |
| 0.3.0 | Observable scenarios, numeric rules, graph exchange, private replay, diagrams and browser playground. Receiver policy unchanged. |
| [0.2.0](https://github.com/EAGER-KR/robot-evidence/tree/bdb27c160b24e598a9bd4bc18c7425a95c169324/eager-kr) | Single-source interface, worked examples, substitution checks and analysis of the 588 deliveries. The original raw-record API remains available. |

Install from a checkout with `python -m pip install ./eager-kr`. Record `git rev-parse HEAD`, the Python version and `python -m pip freeze` with each run. Check the installed version with `python -c "import eager_kr; print(eager_kr.__version__)"`. This is a source distribution for research. No PyPI publication is implied.

## Reproduction scope

Follow [validation](eager-kr/docs/VALIDATION.md) for dependencies, test commands and the distinction between synthetic verification and archived simulation results. The public aggregate files cannot regenerate paired trajectories, contact histories or timing measurements. The simulation does not establish hardware safety.

## Licensing

This release adds no software or data license. Public access does not by itself grant general permission to redistribute the implementation, data or third-party assets. Consult the rights holders for permissions beyond those already granted. Retain original attribution and consult upstream terms for external materials. See [citation metadata](CITATION.cff).
