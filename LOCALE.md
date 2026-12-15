# Any language from day one

An app can launch in one language. Its code must never be tied to one. Build so that adding a language means adding a file of translations, never a refactor: strings in catalogs, formats from the locale, layouts that grow and flip, type that covers the scripts. This costs almost nothing on day one; retrofitting it touches every screen.

**Why.** Translated text changes length: English labels up to 10 characters grow 200-300% in European languages, 11-20 characters 180-200%, over 70 characters about 130% [standard, W3C "Text size in translation", IBM figures]. Many scripts are taller than Latin and need more line height; Chinese and Korean characters take about two Latin widths each [standard, same]. Plural rules differ: English has 2 forms, Russian 4, Arabic 6 [standard, Unicode CLDR]. Every platform ships the machinery; using it from the start is the whole trick.

## Rules

| # | Rule | How |
|---|---|---|
| 1 | **No user-visible string in code.** | Every string lives in the platform catalog with a key and a note for translators: labels, placeholders, accessibility labels, alt text, errors, empty states, notifications, emails, store text. Platform tools below. |
| 2 | **Whole sentences with named placeholders, never concatenation.** | `"{name} invited you to {project}"`, not `name + " invited you to " + project`. Word order changes between languages. Never split a sentence across two elements to style one word; use rich-text tags in the message (`<b>{count}</b>`). |
| 3 | **Plurals, gender and select through the catalog.** | ICU MessageFormat `{count, plural, one {# item} other {# items}}` or the platform's plural resource. Never `n === 1 ? a : b`. |
| 4 | **Format with the locale, never by hand.** | Dates, times, numbers, currency, percentages, units, lists, relative time, sorting: `Intl.DateTimeFormat`, `NumberFormat`, `PluralRules`, `RelativeTimeFormat`, `ListFormat`, `Collator` (web); `.formatted()` and `FormatStyle` (Apple); `android.icu` (Android); `intl` (Flutter). Store times in UTC, show them in the user's time zone. First day of the week and 12/24 h come from the locale. |
| 5 | **Layout survives the longest translation.** | No fixed width on anything with text; `min-width`, never `width`. Wrap before truncating; truncated text is readable in full somewhere (tooltip on pointer, detail view on touch). Size checks use the longest translation, or short labels × 3 when there is none yet. STABILITY.md rule 3 uses the longest translation. |
| 6 | **Start and end, never left and right.** | CSS logical properties (`margin-inline-start`, `padding-inline`, `inset-inline-end`, `text-align: start`, `border-start-start-radius`); Tailwind `ms-` `me-` `ps-` `pe-` `start-` `end-` `text-start`; SwiftUI `leading`/`trailing` (automatic); Android `start`/`end` with `android:supportsRtl="true"`; Compose `start`/`end`; Flutter `EdgeInsetsDirectional`, `AlignmentDirectional`. Web root: `<html lang="…" dir="…">`. Motion with a direction (push from the side, swipe to go back) flips too. |
| 7 | **Mirror only what points along the reading direction.** | Mirror back, forward, chevrons, arrows, progress, undo/redo, text-alignment and list icons. Don't mirror media controls (play, rewind), clocks, checkmarks, logos, physical objects, numbers [standard, Material bidirectionality; Microsoft mirroring]. Compose ships `Icons.AutoMirrored`; on the web mark mirrored icons with a class and `transform: scaleX(-1)` under `[dir=rtl]`. |
| 8 | **Type covers every target script.** | Font with the glyphs, or a per-script fallback stack (Noto covers almost every script). Taller scripts (CJK, Thai, Devanagari, Arabic) get a line-height step up through `:lang()` or a locale token. No letter-spacing on Arabic and other joined scripts. No faux italic or bold on CJK. No `text-transform: uppercase` for meaning: Turkish i/İ and German ß break, and most scripts have no case; write the case into the string if the design needs it. `hyphens: auto` needs a correct `lang`. |
| 9 | **No text inside images or icons; no flags for languages.** | Text in pictures can't be translated. A flag is a country, not a language. The language picker lists each language in itself: Español, English, Deutsch, 日本語. |
| 10 | **The user picks the language; the system default comes first.** | Start from the device or browser language; offer an in-app switch. iOS and macOS: per-app language in Settings works once the app has more than one localization. Android 13+: per-app language through `localeConfig` (generated automatically from AGP 8.1). Web: one URL per language (`/es/`, `/en/`) with `hreflang` (each page lists itself and all others, plus `x-default`); never auto-redirect by IP or `Accept-Language`, suggest the other version with a banner instead [standard, Google Search Central]. Store listings and screenshots localized. |
| 11 | **People data is not English-shaped.** | One "full name" field (first/last optional); address fields by country; phone in E.164; currency always with its code; no ASCII-only validation of names. |

## Platform tools

| Platform | Catalog | Plurals and formats | Pseudo-locale test |
|---|---|---|---|
| Web (React, Next, Vue, Svelte) | ICU messages: FormatJS/react-intl, next-intl, i18next with ICU, vue-i18n | ICU plural/select; `Intl.*` | a pseudo locale in the library (accents, +40% length, brackets) and `dir="rtl"` on `<html>` |
| iOS, iPadOS, macOS | String Catalog `.xcstrings`; `String(localized:)`; SwiftUI `Text("…")` is localizable by default | plural and device variants in the catalog; `.formatted()` | Xcode scheme, App Language: Double-Length, Right-to-Left and Accented pseudolanguages |
| Android | `res/values/strings.xml` + `values-<lang>/`; Compose `stringResource` | `<plurals>` + `pluralStringResource`; `android.icu` | `pseudoLocalesEnabled true` in debug; `en-XA` (long, accented), `ar-XB` (RTL) |
| Flutter | `flutter gen-l10n` with ARB files (`l10n.yaml`) | ICU plural/select in ARB; `intl` | a pseudo ARB plus `Directionality(textDirection: TextDirection.rtl)` |
| React Native, Expo | `expo-localization` + i18next or FormatJS | ICU; `Intl` (Hermes) | pseudo locale + `I18nManager.forceRTL(true)` in a dev build |

Folder: `src/i18n/` (web, RN) or the platform default. Keys name the meaning, not the text: `checkout.pay.button`, not `pay_now`. The source language file is the only one written by hand; the rest come from translation.

## In the system

- **Phase 1 (PRODUCT-BRIEF.md):** languages at launch, languages likely next, any right-to-left or non-Latin script. Unknown: "one language at launch, built for any; RTL tested".
- **Phase 2 (TYPOGRAPHY.md):** the family covers the scripts, or the fallback stack is named; line-height step for tall scripts.
- **Phase 4 (ICONS.md):** each directional icon marked "mirrors".
- **Stack (STACK.md):** the i18n library is chosen with the framework.
- **`spec` (COMPONENT.md):** strings are keys; the longest translation is the size case; start/end only.
- **`spec` (SCREEN.md):** dates, numbers and money name their format; no sentence split across elements.

## Check

In review, run the app in the pseudo-locale and in right-to-left. A hard-coded string, concatenation or hand-made plural is severity 2. Text clipped or overlapping in the pseudo-locale is severity 3. Layout broken in RTL is severity 3 if a right-to-left language is planned, else 1. The edit hook flags `left`/`right` properties and suggests the start/end form.
