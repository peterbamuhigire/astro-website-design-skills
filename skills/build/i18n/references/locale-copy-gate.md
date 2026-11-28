# Locale copy release check

Run this check through [i18n](../SKILL.md). The canonical website CI runs it against the public build. For a local release check, run `python scripts/validate-locale-copy.py dist --manifest locale-copy.json` from the engine, or use the project-relative path to the engine script.

Keep `locale-copy.json` in the project root. It has `version: 1` and a `pages` list. Each French, Kiswahili or Luganda page in the public build has one entry:

| Field | Evidence |
|---|---|
| `page`, `locale` | POSIX path within the public build and the exact rendered HTML language tag |
| `rendered_sha256` | SHA-256 of the exact HTML file bytes from the reviewed build, written as lowercase hexadecimal |
| `route` | `french-native-copy`, `swahili-native-copy` or `language-standards/luganda-native-copy`, as executed |
| `brief` | `market`, `reader`, `purpose`, `register` and `source_revision`. Also keep the glossary, protected values and constraints in the reviewer packet. |
| `target_only_reread` | Boolean recorded after reading editable copy without the source |
| `items` | Explicit `id`, `kind`, `source` and `target` for each translated string. Types are `copy`, `cta`, `form`, `consent`, `metadata`, `navigation`, `state` and `testimonial`. Include text from shared components and assistive names. |
| `review` | Actual review with `status` of `approved`, `reviewer`, `market`, `sector`, ISO `date`, and `sha256` of the exact reviewed record excluding `review` |

Read the release HTML as bytes when computing `rendered_sha256`. Include that field when computing the review digest. In Python use `json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"))` after removing the `review` field and apply SHA-256 to its UTF-8 bytes. Release the same reviewed HTML. Changes to the HTML, copy inventory or brief require a fresh review.

Generate the site and copy inventory from the same inputs. The script checks the rendered HTML against the reviewed record, the selected route, the briefing and review record, and preservation of named placeholders like `{date}`. A release reviewer still checks the inventory against the page, including copy loaded from separate assets. Inspect link destinations, form errors and recovery, consent choices, navigation, alternate and canonical URLs, and visual fit. The check does not authenticate reviewer identities or assess naturalness, search performance, or idiomatic usage.

Preview unsigned locales privately. Keep them out of the public build and alternate map. Never amend or reuse a synthetic fixture as actual review evidence.
