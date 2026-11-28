# Multilingual Consistency and Language Routing

Use [Language Standards](../SKILL.md) to agree the brief, then apply the [web translation workflow](web-translation-workflow.md).

Use this reference to agree what carries across locales and what must be adapted.

## Copy owners

- **English** — British-influenced East African English. Owner: `east-african-english` (standard) with `content-writing` and `premium-commercial-writing` for structure and persuasion.
- **French** — Francophone (France, francophone Africa, or Canada per audience). Owner: `french-native-copy`.
- **Kiswahili** — `Kiswahili sanifu` for Tanzania, Kenya, and the wider East African region. Owner: `swahili-native-copy`.
- **Luganda** — Central Uganda. Use the [Luganda native-copy route](luganda-native-copy.md) for drafts.

## Mandatory routing

Activate the locale's copy route before drafting any French, Kiswahili or Luganda content:

- Write French through `french-native-copy`. Do not produce French by translating English and editing the output.
- Write Kiswahili through `swahili-native-copy`. Do not produce Kiswahili by translating English and editing the output.
- Use the Luganda drafting route for Luganda. Keep public release subject to named native review.
- `language-standards` (this skill) owns the cross-language tone policy and consistency; the native-copy skills own correctness and idiom within each language.

The order is: agree the message and tone in `language-standards` → write each language version with its native-copy skill → reconcile the versions for consistency (below).

## What stays consistent across languages

- **Meaning and claims**: every language version states the same facts, offers, prices, and guarantees. A promise in one language exists in all.
- **Brand voice and positioning**: warmth, formality level, and personality carry across, even though the grammatical means differ (French `vous`, Swahili honorifics, English courtesy).
- **Structure and conversion intent**: the same page goal, the same call to action intent, the same trust signals — though the exact wording is native to each language, not parallel-translated.
- **Names and proper nouns**: brand names, product names, and legal entities stay identical unless a localized name is deliberately adopted.

## What is allowed to differ

- **Wording and idiom**: each version is written natively, so phrasing, idioms, and sentence shape differ. Parallel word-for-word versions are a failure, not a goal.
- **Register mechanics**: French chooses `tu`/`vous`; Swahili chooses singular-personal vs plural-respectful and honorifics; English uses courtesy and modality. Each is set per language to produce the same felt tone.
- **Examples and cultural references**: localize examples, names, currency, dates, and proverbs to the audience. A Swahili `methali` has no French equivalent and need not.
- **Length**: French commonly runs ~15–20% longer than English; Swahili verb morphology can compress or expand. Design and layout must absorb expansion (see `i18n` and `design-system`).

## Routing into the build

- **Slugs and URLs**: localize per language; never swap only the language prefix. See `i18n` slug rules.
- **SEO/GEO terms**: research keywords natively in each language; do not transpose the English phrase. Coordinate with `seo` and `google-ai-search`.
- **Metadata**: title and description are written natively per language within length limits, not truncated translations.
- **Microcopy, forms, errors, consent and emails**: apply the same copy route and review evidence as for page copy.

## Consistency check before sign-off

1. Claims parity: every fact, price, offer, and guarantee appears in all shipped languages.
2. Tone parity: each version produces the same brand feeling, verified by a native reader per language.
3. Run the target-only reread, then the locale's checklist. French, Kiswahili and Luganda stay **DRAFT — NOT ASSESSED: native review** until a named native reviewer approves the exact copy.
4. No translation artefacts: no calques, no English word order, no English punctuation or number formatting in the non-English versions.
5. Routing integrity: slugs, `hreflang`, and canonical resolve so a language switch lands on the matching page.

6. Run the [locale copy release check](../../../build/i18n/references/locale-copy-gate.md) against the public build.
