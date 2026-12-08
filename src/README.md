# src

- common.py: loads the released VAR outputs from `STUDY_DATA`, the horizon per rate and the Table 2 VAR values.
- run_extension.py: the sealed common-node rescoring. It checks the seal, writes results/extension/primary.json once and refuses to overwrite it.

Both files are covered by the seal in results/freeze.json; do not edit them.
