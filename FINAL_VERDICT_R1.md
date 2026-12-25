# P105U PsEditionGap — final review verdict

Gemini R1 FINAL_VERDICT: FAIL (2026-12-25).
Review conversation: https://gemini.google.com/app/5c4fc27951175c45

The 70.28% headline arithmetic reproduces from summary.json strata,
but the reviewer failed the deliverable on evidence and validity:
manual-audit notes are program-template backfills of parser fields
(self-certifying, not independent hand audit; fetch_error cases
unchecked, pilot audit file missing); no ps-edition-gap CLI entry
point in the pack and error paths not fail-closed; analyze.py cannot
regenerate summary.json sensitivities/track_b/audit fields; LOO only
excludes Microsoft, not all author clusters, and CI ignores author
clustering; Track B misses ./ and .\ root psm1, curl without -f lets
HTTP error pages into the denominator, no comment/string stripping or
multi-line $PSEdition guard handling, so the lower-bound claim fails;
core_discoverable 27.52% contradicts its own definition; wording
conflicts (pilot/main seed, tag-only exclusivity, weighted/unweighted
mixing, repair advice vs Microsoft compatibility warning).

Honest FAIL archive. Numbers above are as-measured by the original
pipeline and are NOT reviewer-validated. Not pushed to GitHub; any
public FAIL archive awaits Sam's approval.
