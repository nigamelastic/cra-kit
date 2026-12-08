This is guidance, not legal advice. Verify with official sources and, if
needed, a qualified professional.

# Translations

`cra-kit` starts in English. Translations are additive: they do not change the
English source of truth, the item IDs, or the official source URLs.

| Language | Obligations | Templates | Review status |
|---|---|---|---|
| English (source) | `content/obligations/` | `templates/` | Human review required |
| Español | `translations/es/obligations/` | `translations/es/templates/` | `[review]` — not signed |
| Français | `translations/fr/obligations/` | `translations/fr/templates/` | `[review]` — not signed |
| Deutsch | `translations/de/obligations/` | `translations/de/templates/` | `[review]` — not signed |

## Rules for every translation

- `id`, `source_url`, `applies_when`, `role`, `verify_date` and `priority` stay
  identical to the English item.
- The disclaimer is translated and still says that this is not legal advice.
- Nothing is marked "compliant", "certified", or "exempt".
- A human reviewer confirms that legal meaning is preserved before a
  translation is used. Each language has an unsigned `review.md` for this.
- If a phrase cannot be translated without changing legal meaning, it is
  flagged rather than guessed.

## Using a translation

`cra-kit generate --language es` (or `fr`, `de`) renders the checklist and
templates from `translations/<lang>/` instead of the English content. The
questionnaire output (`assess`) stays in English for now. Every translated
folder still needs a signed human review before it is treated as final.

## English glossary

See [translations/en.md](en.md) for the plain-language glossary used across the
English content.
