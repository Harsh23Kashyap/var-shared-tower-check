# validate

- validate_extension.py: an independent check of results/extension/primary.json, written from PROTOCOL.md, the released arrays and Table 2. It imports nothing from src/ or scripts/. It runs 70 checks and 7 planted corruptions. Usage: `python validate/validate_extension.py [output json]` (default output results/extension-validation.json, which it will not overwrite).
