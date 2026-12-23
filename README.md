# HRLX Language Lab

Public, generic validation utilities for supplemental language-pack JSON. No production dictionaries, user data, app source, secrets, signing material, private repository access, or proprietary fixtures belong here.

Run: `python3 -m unittest discover -s tests -v`

The pack builder accepts a UTF-8 word list (whitespace-separated, comments start with #), and emits deterministic JSON. Input order is an authored priority, not empirical usage frequency. Tests use tiny illustrative fixtures only. There are no external data dependencies.
