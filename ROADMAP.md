# AEGIS AI roadmap

The project prioritizes reliable learning, clear feedback and privacy-conscious defaults. This is a proposed sequence of work, not a promised release calendar. Maintainers may re-prioritize after real user feedback.

## Shipped in v0.2.0

- [x] Windows Tkinter desktop UI
- [x] Optional local Ollama tutor with streaming, stop and retry
- [x] Six lessons and eight fictional investigations
- [x] Saved chat history, exercise progress and field notes
- [x] Plain-text note export
- [x] Unit and GUI regression tests, Windows CI workflow

## Next: reliability and onboarding

- [ ] Ask volunteer learners to try the setup guide and report specific blockers. Update the documentation from their feedback.
- [ ] Add a manual release smoke-test checklist covering installation, model selection, stop/retry and persistence.
- [ ] Improve model/offline failure messages and cover more error paths in tests.
- [ ] Document minimum practical hardware expectations based on measured results; avoid promising response speeds.
- [ ] Capture real, sanitized screenshots of Tutor, Practice and Review.

**Ready to release when:** identified critical regressions are fixed, the test workflow passes, and a clean Windows setup and real-model chat have been manually checked.

## Then: learning and accessibility

- [ ] Expand fictional, defensive cases with progressively harder evidence and actionable explanations.
- [ ] Add lesson navigation improvements and clearer progress summaries.
- [ ] Audit keyboard-only navigation, contrast and high-DPI layout. Test fixes at multiple window sizes.
- [ ] Explore optional local storage protection and explain migration risks before implementation.
- [ ] Evaluate model compatibility with documented manual tests, including low-resource computers.

**Ready to release when:** new content has been reviewed for correctness, existing databases remain readable, and the relevant tests and accessibility checks pass.

## Later: evaluate from demand

- [ ] Consider signed or reproducible Windows packaging and simpler update tooling.
- [ ] Investigate additional operating systems if contributors can test and maintain them.
- [ ] Consider an optional local-only lesson format that educators can contribute and review.

These items are exploratory. No dates or implementation commitments are implied.

## How to participate

Open an [issue](https://github.com/jasonfred6/aegis-ai/issues/new/choose), describe a real learning or usability problem, and link a reproducible example if you can. Labeling and milestone decisions should reflect actual work. Do not add public usage counters, performance claims or testimonials without evidence.

