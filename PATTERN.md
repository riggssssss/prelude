# Spec a pattern

A pattern solves a recurring problem by combining components: form filling, error recovery, empty state, destructive confirmation. Spec once so screens stop solving it their own way.

1. **Is it a pattern?** Appears (or will) on ≥ 2 screens. Check `design/patterns/` for a similar one. Done: new or variant of existing.
2. **Problem.** What the user tries to do, what can go wrong, what they need to know at each moment. Done: one sentence, no component names.
3. **Solution.** Step sequence or box sketch, existing components linked. Missing component: `component` mode first. Done: every part is a documented component.
4. **Context variants.** Mobile/desktop, first-time/returning, with/without data, online/offline: those that apply. Done: each has its concrete difference.
5. **Content.** Real copy per `design/content/voice-and-tone.md`: titles, errors, buttons (verb + object), confirmations. Done: real text per state, no lorem ipsum.
6. **Accessibility and motion.** Focus order, screen reader announcements, focus management on open/close, choreography with MOTION.md tokens. Done: concrete rule per point.
7. **Write page** with pattern template (DOCUMENT.md) at `design/patterns/<name>.md`, link from `design/README.md`, CHANGELOG entry.
