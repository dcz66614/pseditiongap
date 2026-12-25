# PsEditionGap — FAIL (honest archive, 2026-12-25)

> Gemini final review R1 FINAL_VERDICT: FAIL. Headline arithmetic
> reproduces but audit/CLI/Track B/LOO evidence failed review;
> see FINAL_VERDICT_R1.md. Not reviewer-validated, not pushed.

# PsEditionGap
Audit whether PowerShell Gallery modules declare their PowerShell
edition (Desktop/Core), carry a PSEdition tag, or imply Core via a
PowerShellVersion >= 6.0 floor. Modules with none of the three are
"unresolved": Gallery treats untagged modules as Desktop and Core
discovery (`Find-Module -Tag PSEdition_Core`) cannot surface them.

Headline (2026-12-25, top-10,000 latest stable PSModule frame,
stratified n=1,200, eligible 1,192): **70.28% unresolved**
(95% FPC CI 67.93-72.63%; 838/1,192 unweighted 70.30%).
Active (published >=2025) 128/344 = 37.21%; pre-2020 325/347 = 93.66%.

## CLI
`ps-edition-gap Pester` (exit 0 resolved), `ps-edition-gap ExchangeBuild`
(exit 1 unresolved), unknown module exit 2. Also `--manifest FILE`.
Pure Python stdlib, no PowerShell/.NET, no package unpack/execution:
manifest text is read from Gallery Content pages.

Boundary: declaration/discovery gap only. Unresolved does not mean
the module fails on PowerShell 7.
