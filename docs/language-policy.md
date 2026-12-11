# Repository language policy

English | [简体中文](language-policy.zh-CN.md)

English is the primary maintained language for the public GitHub repository. Human-readable documentation is provided in multiple languages, currently English and Simplified Chinese. Additional languages can be added as needed. There is one implementation and one set of machine interfaces across languages.

| Content | Convention |
|---|---|
| Authored identifiers, filenames, code comments, docstrings, tests | English |
| CLI commands, option names, errors, JSON keys, rule IDs, status values | English; do not create localized protocol variants |
| Specs, API mappings, recipes, contribution rules, issues and PR templates | English is the maintained reference |
| README, tutorials, explanations and other prose | Provide multilingual versions with navigation in each maintained language; add languages as needed |
| Source snapshots, upstream notices, game text and test inputs | Preserve original content; do not translate or change pinned bytes |
| Future product UI | Localize when required; keep protocol values independent of display text |

Use `README.zh-CN.md` beside `README.md`, or `<topic>.zh-CN.md` beside `<topic>.md`. Translations preserve IDs, commands, code, support status, caveats and sources. Chinese navigation links to Chinese prose rather than silently falling back to English or using summary-only placeholders. Update translations with the reference, or explicitly mark them out of date. Original licenses, source code, machine templates and agent execution files retain their original language and are labeled accordingly. Translations share the canonical rule/evidence ledger.

Code examples retain the source game's text when demonstrating a faithful port. Third-party license texts and copyright notices remain intact. English contribution is preferred; existing Chinese discussions can be clarified in English during triage rather than rejected.

Documentation language does not change CLI behavior, original game UI or input data. Run `python scripts/check_documentation.py` to check maintained page pairs and local navigation; semantic review of translations remains required.
