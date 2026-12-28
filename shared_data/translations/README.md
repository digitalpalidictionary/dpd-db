# shared_data/translations/

One folder per language, named by its code. The code finds languages by looking here, so nothing in Python changes when one is added.

| File | Contents |
|---|---|
| `settings.json` | Dictionary name and description, and the translated buttons, labels and sentences of the interface. The English side must stay exactly as it is. |
| `prompt.txt` | Instructions for the AI translator: style, terminology, reply format. |
| `dictionary.tsv` | English text → translation for everything in the database: meanings, notes, set names, root meanings, sutta information, abbreviations, help. Generated, but can be corrected by hand. Line breaks are written as `\n`. |

## Add a language
1. Copy `vi/settings.json` and `vi/prompt.txt` to a new folder, e.g. `th/`.
2. Translate the right-hand side of `settings.json`, and rewrite the language-specific rules and examples in `prompt.txt`. Keep the reply format rules, `⟦⟧` and `⏎`.
3. `just translate th` fills `dictionary.tsv` through the `claude` CLI. Try `--limit 300` on the script first and read the result.
4. `just export-goldendict-lang th` builds `dpd-th`.
5. `uv run pytest tests/exporter/goldendict/test_ui_translations.py tests/tools/test_dictionary_translator.py` checks the new folder.

## Update a language
Run `just translate vi` after a data update. Only new or changed English text is sent, and existing lines are never overwritten. Do not edit `dictionary.tsv` while it runs.
