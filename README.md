
  da-1-3, da-1-4, da-17-1, da-17-3, da-17-5, da-19-1, da-19-3, da-19-4, da-19-6	 were specifically chosen for the "synthetic pipenile fitting" experiments as a "dev/train" split because i do not have  the space needed. The are the only tasks with >10gb files each. i would need ~ 70gb free for them as the test requires a clean install in each folder

## Excluded / Flagged Tasks (BiomniBench-DA v2.0.0)

In our sensitivity analysis, **7 tasks** (`da-6-2`, `da-18-7`, `da-20-1`, `da-13-3`, `da-13-5`, `da-17-3`, `da-20-3`) are excluded, leaving **43 tasks** across all **21** source papers. **None of these 7 tasks were substantively revised in BiomniBench-DA `v2.0.0`** (per `phylobio/BiomniBench-DA` `docs/CHANGES_v2.0.0.md` — they only received the global `v2.0.0` template sync, with data files unchanged):

- **`da-6-2`, `da-18-7`, `da-20-1` (flagged as benchmark-broken by OmicOS):**
  - `da-18-7`: Question asks *"mutually exclusive or co-occurring"* (bidirectional), but the rubric forces a one-sided Fisher's exact test.
  - `da-20-1`: Top cell-type pairs tie within `<1%`, and the rubric's cited markers (`ACTA2`/`TAGLN`) contradict its required answer.
  - `da-6-2`: Question asks for dynamic temporal patterns, but the rubric requires significance at all 4 timepoints before pattern encoding (discarding transient/late-onset genes).
  - *(Note: OmicOS's 4th flagged task, `da-12-4`, was already removed in BiomniBench-DA `v2.0.0`.)*
- **`da-13-3`, `da-13-5`, `da-17-3`, `da-20-3`:** Also unchanged in `v2.0.0` (`da-13-3` and `da-13-5` contain unfixed `skiprows=3` vs. row-2 header bugs caught unanimously `0/3` by our judge).

### Citation
- **OmicOS:** Zeng, Z. et al. (2026). *OmicOS: A Comprehensive Omics Ecosystem Infrastructure and Agent System for the AI Era*. bioRxiv `doi:10.64898/2026.06.11.731775` — https://www.biorxiv.org/content/10.64898/2026.06.11.731775v1