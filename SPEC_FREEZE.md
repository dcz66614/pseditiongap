# P105U PsEditionGap — SPEC FREEZE (2026-12-25, before pilot)
Ideation: Gemini https://gemini.google.com/app/10617260e1cf45c4 (expected
30-65% unverified, not adopted).
Mechanism (independently verified 2026-12-25): CompatiblePSEditions
(Desktop/Core) is the manifest edition declaration (5.1+); unset =
null/importable regardless, but Gallery: modules without
PSEdition_Desktop/PSEdition_Core tags are considered Desktop;
Find-Module -Tag PSEdition_Core is the Core discovery route.
PowerShellVersion>=6.0 implies Core-only runtime floor.
Sources: learn.microsoft.com module-psedition-support,
package-manifest-affecting-ui, about_Module_Manifests (read 2026-12-25).
Frame: PowerShell Gallery OData v2, IsLatestVersion=true,
IsPrerelease=false, Tags contains PSModule, order DownloadCount desc,
top 10,000, frozen snapshot with sha256. DownloadCount may saturate
(Int32); rank only, no download-weighted claim if saturated.
Per module: fetch Gallery Content HTML for <Id>.psd1 (text only, no
package unpack/execution), strip tags, parse manifest keys with a
comment/string-aware static parser. RootModule .psm1 content fetched
only for Track B when named in manifest and same-folder.
Definitions (leaf classes, closed):
- declared: non-empty CompatiblePSEditions with Desktop/Core value.
- tag_resolved: OData Tags contain PSEdition_Desktop or _Core.
- floor_resolved: PowerShellVersion >= 6.0.
- headline unresolved: none of the three.
- fetch_error / parse_error / no_manifest: separate, Manski bounds.
- eligible = successfully parsed manifest.
Track B (secondary): unguarded removed-cmdlet token (WMI v1, EventLog,
Add-PSSnapin/Get-PSSnapin, ConvertFrom-String, New-WebServiceProxy)
in root .psm1 text, excluding comment lines and lines mentioning
PSEdition/Desktop/Core guard in same line; reported only among
modules whose root psm1 was fetched; never mixed into headline.
Pilot: stratified by rank decile (10 strata x 24), n=240, seed 10581.
Gates (any fail NO-GO, no relaxation): frame>=10000 fetched rows
(or all if fewer, disclosed); eligible>=200/240; fetch+parse<=5%;
frame-weighted headline>=15%; >=20 distinct authors among headline;
excl largest author headline>=12% (weighted, author removed);
active (Published>=2025-01-01) headline>=10%; hand audit 20/20
parse checks agree.
Main (if pass): stratified n=1200 (10x120, pilot included disclosed),
frame-weighted headline, stratified FPC CI, author cluster LOO,
active/stale, rank-decile, Manski, sensitivities: tag-only,
declared-only, floor>=5.1, Track B overlap.
Audit main: 80 across leaf classes, full manifest excerpts (relevant
keys + tags), hand-written notes, CP bound.
CLI ps-edition-gap: <module> [--version V] | --manifest FILE;
exit 1 unresolved, 0 resolved, 2 error fail-closed. Pure stdlib.
Boundary: declaration/discovery gap only; does not claim module fails
on Core, nor that Gallery UI hides it.
