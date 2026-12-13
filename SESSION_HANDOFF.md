# Session Handoff

**Read this first.** This file is the fast-path for any agent (or the user)
picking up work on `ai-resume-generator`. It answers "what's the state of
things and what do I do next" without re-reading the whole repo. See
`CLAUDE.md` for the hygiene rule that keeps this file trustworthy — update it
before you end your turn.

For deep context on *why* the project is shaped this way, see `README.md`
(product pitch + architecture), `PRD.md` (product spec), `TECH_SPEC.md`
(implementation spec). For the full phased task list, see `TODO.md` —
this file only summarizes the current front line.

## What's done

- **Slug collision guard (2026-12-13).** Same company+title on the same day used to rely on a soft prompt rule ("append -b until mkdir succeeds"), which an agent can skip and then overwrite the earlier run. `scripts/claim_slug.py <base>` now atomically mkdirs `output/<slug>/` (base, then -b, -c...) and prints the slug; `resume-gen` task step 2 calls it; `tailor_resume.md` paths say `<slug>`. 3 tests, 99 pass. Host-side only (no Docker rebuild). Not yet seen on a live run; the user's original "missing second job" case was not reproducible from output/ (every logged slug has its own folder), so the cause is unconfirmed.

- **Thailand header variant (2026-12-13).** `meta.location_variants.thailand` = "Bangkok, Thailand" in master.yaml/example/sample; `tailor_resume.md` §3a2 sets it for Thailand-based JDs (validator already allows any variant). Docker rebuild needed. The older derived `master.th.yaml` (Pathum Thani) is superseded for the header; its meta has no variants, so don't mix it with new runs.

- **Alberta relocation header (2026-12-13).** `master.yaml` `meta.location_variants.alberta` = "Toronto, ON (willing to relocate to Alberta)". `prompts/tailor_resume.md` §3a3: for Alberta-located JDs only, the agent sets `meta.location` to that string verbatim. `validate.py` lets `meta.location` equal the base OR any `location_variants` value (rest of `meta` still locked); schema allows `location_variants`. Test added; 96 pass. Needs a Docker rebuild (`docker build -t resume-gen .`) to take effect; not yet run on a real Alberta JD (header may wrap, check render). `output/thailand-market/master.th.yaml` is a derived copy without the variant, so Thai runs are unaffected.

- **Header redesign, option A (2026-12-13).** `templates/resume.tex.j2`: left-aligned large name + accent profile tagline (`meta.taglines[profile]`, falls back to `general`; computed in `render_pdf.render_tex`), contact block right-aligned in 3 lines, heavy accent rule; section headings now accent-colored. The red KPI "impact line" (highlights) is **no longer rendered** (PDF or DOCX) because it duplicated the Summary; `prompts/tailor_resume.md` §4a retired it (agents must not write `highlights`), `coverage.instance_segments` no longer counts highlight labels. Schema/validator still accept `highlights` (old instances still validate). Saves ~2 lines/page; the existing §6 backfill rule (`lines_free` >= 2) fills them. Verified by re-rendering 3 existing instances (1 page each, header fits on one line). Tests 95 pass. Docker image rebuilt. Not yet run end-to-end through a fresh agent tailor run.

- **Thailand-market general resume (2026-12-13).** `output/general-bd-pm-thailand-2026-12-13/` (1 page, fast/Sonnet, ~$4). Header: Pathum Thani, Thailand. `master.yaml` `meta.phone` is now the Thai mobile number (see master.yaml) for ALL resumes (global; `meta.location` stays Toronto, ON). Thailand base is a derived bank `output/thailand-market/master.th.yaml` (git-ignored; = master.yaml with meta.location Pathum Thani and the "Relocated to Toronto" sentence replaced; run with `RESUME_GEN_MASTER=output/thailand-market/master.th.yaml`; it can drift from master.yaml). Dedup pass (no template change): summary is positioning-only (no restated bullets/years/PMP), GPA only in Education, PMP only in Certifications, banner only "5+ yrs". Those edits were hand-applied to that instance + th bank, since there is no automated duplicate check. Composite JD: `output/thailand-market/jd.txt`.

- **Web default tier = fast (2026-11-17).** Fast Sonnet is the main path; Best quality is an opt-in button. Server default also `fast`.
- **Screenshot-of-the-posting input (2026-11-05).** LinkedIn blocks copying a
  JD, so `scripts/jd_from_image.py` reads 1-8 screenshots via a short headless
  Claude (Sonnet/low, `Read` tool only, scratch dir cwd) and returns plain text.
  Web: "Add screenshot" button (+ paste an image into the box) -> `POST
  /jd-from-image` -> text lands in the textarea for review, then Generate
  (client downscales to 2400px JPEG; server sniffs magic bytes, own 2-slot cap).
  CLI: `./resume-gen shot1.png shot2.png [--cover --fast]` transcribes first.
  Verified live on a rendered fake posting (web + script); CLI tested with a
  stubbed `claude`; `tests/test_jd_from_image.py` (95 tests green). Host-side
  only: no Docker rebuild needed. NOT yet tried on a real LinkedIn screenshot
  or a phone upload (HEIC may fail in Chrome's canvas decode).
  Note: the working tree also holds the other agent's uncommitted work
  (fill-the-page rule, General-résumés card move); nothing here is committed.
- **Resume refinement Steps 4-5: bank enriched from the user's answers
  (2026-10-13).** Fixed 5 overclaims (Otsuka budget 'managed' -> contributed,
  'on time' removed; LG Chem NLEM 'secured' -> supported; Winnergy 90% was 4
  drugstore chains + clinics not hospitals; Winnergy budget 'owned' ->
  managed, CEO approved). New bullets: `ot_trials` (3 trials, 1 protocol,
  CRO), `ot_rd_lead` (directed 3 R&D scientists, dotted-line), `ot_hcp`,
  `lg_psp_ops` (PSP KPIs, AE reports, HCP coverage navigation),
  `lg_advisory`, `win_vendors` (10+), `boots_psp` (PSP enrollment). Updated
  `ot_launch` (4 projects, 1 launched), `lg_patient_access` (contributed to a
  PSP that launched, exact 'Patient Support Program (PSP)'), `lg_sourcing` (2
  co-negotiated licensing deals), `lg_feasibility` (5 P&L cases), AE reporting
  on Otsuka/LG/Boots. New `patient_access` skill group, `hl_retention` label
  -> 'repeat-order rate', thaifest title back to 'Public Relations Intern'
  (Foundation's own title; still `section: volunteer`). Code: per-JD
  `education[].coursework` (8 catalog-verified Northeastern titles; 5
  user-remembered titles unverified, see REFINEMENT_QUESTIONS.md), cover-letter
  `letter_facts` (Canadian-coverage self-study). User decisions: work auth
  stays OFF; 'AI tools (ChatGPT, Claude Code)' on EVERY resume (overrides
  critique); no CRM. 84 tests green, image rebuilt, backup synced.
- **Resume refinement from recruiter critique, Steps 1-3, 5 (partial), 6-8
  (2026-10-13).** Source: user's `resume_refinement_prompt.md` (critique of
  the Lilly PSP resume + letter). Done: `master.yaml` summaries say "more
  than five years in pharma and medtech" (not "seven years", which counted
  part-time Boots) + Toronto relocation sentence; `hl_experience` = "5+ yrs";
  22 bullet variants de-dashed/de-buzzworded (no facts added); dairy paper
  moved to relevance-gated `publications`; `thaifest` retitled "Public
  Relations Volunteer". Code: experience **sections** (`section` per role +
  `experience_sections` headings: Pharmaceutical & Medical Device /
  Community Pharmacy / Volunteer & Community / Additional), deterministic
  **reverse-chronological** order within sections (replaces part-time-last
  rule), language subsets validated, optional `publications`. Prompts:
  summary claims must have an on-page bullet; AI tools gated off
  non-technical JDs; cover-letter anti-parroting/relocation/PSP-thesis rules.
  Pushed back (user informed): CEO/legal/finance/vendor claims kept in bank
  (they're backed; the new on-page rule fixes the Lilly overclaim); "Clinical
  Pharmacy" heading rejected for "Community Pharmacy" (Boots is retail;
  "clinical pharmacist" means hospital practice in Canada); kept "customer
  experience" in `win_retention` pm (real fact + Lilly JD term; removing it
  cost 2 covered terms). Free deterministic preview:
  `output/lilly-psp-associate-2026-10-13-preview/` (48%, 1 page, 4 lines
  free). Old instances no longer validate (bullet text changed); expected.
- **General BD + PM resumes (2026-10-08/09).** User applies from their phone
  and can't customize per posting, so built reusable "general" resumes from
  hand-written composite JDs (scratchpad only, not committed): combined BD+PM
  `output/general-business-development-project-manager-2026-10-08/` (51%),
  PM-only `output/general-project-manager-2026-10-09/` (58%), BD-only
  `output/general-business-development-manager-2026-10-09/` (40%). All 1 page,
  opus tier. BD is lower because its JD terms (pipeline, CRM, licensing) are
  generic; `coverage.md` lists master-has-it swaps. No master.yaml changes.
- **Safari/phone disconnect diagnosed (2026-10-08), NOT fixed.** `web/app.py`
  `_run_pipeline`/`_run_cover` run `resume-gen` as a subprocess tied to the
  streaming HTTP response; when iOS suspends the tab, `emit` raises
  BrokenPipeError, the subprocess is orphaned with a closed stdout pipe and
  dies, and no result/tracker push happens. Also explains seeing a 2-page PDF
  mid-run (overflow loop's first render) when peeking at a running job.
- **Repo state (2026-10-13):** `web-ui-refresh` fast-forward merged into
  `main` and pushed (main = origin/main); `web-ui-refresh` branch still exists.

- **General Pharmacy Assistant resume: 13%→64% (2026-10-07).** User wanted a
  general resume at >50% coverage. Built a composite JD from Shoppers/Rexall/
  Walmart/Job Bank postings, ran `resume-gen --fast` (first pass 13%). Then,
  per [[raise-coverage-by-enriching-master]], asked the user which Boots
  pharmacist duties were real and added only confirmed ones to `master.yaml`:
  4 `general`-variant Boots bullets (`boots_dispensing`, `boots_inventory`,
  `boots_records`, `boots_service_compliance`) + a `pharmacy_ops` skills group
  (general profile). NOT added (unconfirmed): insurance/billing/cash handling,
  named pharmacy software. Re-run: `output/general-pharmacy-assistant-2026-10-07-b/`,
  **64% (16/25)**, 1 page, validated. Old 13% draft (no `-b`) is superseded.
- **TMU Operations Project Specialist cover letter (2026-10-07).** Ran
  `./resume-gen cover-letter output/tmu-operations-project-specialist-2026-10-07`;
  1 page, PDF + DOCX, ~$0.79. Draft for user review; not submitted. What's
  next is unchanged.
- **Mobile access (2026-10-06).** Tailscale + `tailscale serve` exposes the
  generator (443) and tracker (8443) to the user's tailnet only. See README
  "Using it from your phone".
- **Policy change: `thaifest` is no longer a pinned/always-included role
  (2026-09-29).** Standing user instruction: include the PR-internship role
  only when it matches the JD, otherwise drop it entirely for page space —
  overriding the prior §3b rule that kept it (trimmed to one bullet) on every
  resume for Canadian-experience continuity. Updated
  `prompts/tailor_resume.md` §3b (now "relevance-gated", mirrors `yorkta`'s
  treatment) and the §6 overflow-cut floor (removed `thaifest` from the
  "never drop a role's last bullet" list; `boots` is still pinned/exempt,
  unchanged). Documented the trade-off inline: dropping `thaifest` reopens a
  visible Experience-section recency gap (Boots ends Aug 2024; the 2024–2026
  M.S. is in Education, not Experience) — accepted per the user's explicit
  instruction, not a bug. Applied immediately to
  `output/cencora-program-manager-2026-09-29/instance.yaml` (JD is pharma
  call-center/PM work, no PR/marketing relevance): dropped `thaifest` role +
  its `priority_order` entry, which freed 5 lines; used 2 of them to restore
  `lg_xfn_kpi` (previously overflow-cut, good JD fit — KPI reporting /
  cross-functional recommendations) to LG Chem. Re-rendered deterministically:
  **1 page, 3 lines free, exit 0**, coverage unchanged at 21% (structural
  edits, not new covered terms). Not yet exercised on a fresh paid tailor run
  to confirm the agent applies the new §3b rule correctly from scratch.
- **Cencora Program Manager: 2-page overflow-cap hit resolved manually
  (2026-09-29), no LLM spend.** The automated tailor run
  (`output/cencora-program-manager-2026-09-29/`, 21%, 5/25) hit the 5-attempt
  overflow cap still ~3 lines over one page (§6 correctly stopped rather than
  shrinking fonts/margins — see `omitted.md` for the trim history). User
  asked for three specific manual edits: (1) drop the `hl_experience`/`hl_gpa`
  highlights line entirely; (2) remove the `certifications` section and fold
  "Project Management Professional (PMP) certified" (full name, per user
  follow-up) into the Northeastern education `detail` line instead, after the
  capstone mention; (3) recategorize the 4 skill groups for JD fit — dropped
  `Pharmacovigilance & drug safety` (pharma-R&D term, mismatched to this
  call-center/patient-support-program JD) and the `Stakeholder management` /
  `Client, patient & stakeholder engagement` duplication, added `Vendor &
  contract management`, `Change management`, `Health & safety compliance`
  (all pre-existing `pm`-profile bank items, nothing invented). Change (2)
  required editing `master.yaml` itself, since `education[].detail` is a
  locked verbatim field — appended the same PMP text to the Northeastern
  entry there (true fact, already listed in `certifications`), then
  `resume-master-sync` run and verified in sync (new snapshot
  `master.2026-09-29T175115.yaml`). Re-rendered deterministically
  (`resume-gen render`, no LLM): **1 page, 0 lines free, exit 0**, coverage
  unchanged at 21% (these were formatting/space edits, not content-coverage
  ones).
- **B. Braun manual swap-B: 16%→20% (2026-09-28), no LLM spend.** User asked
  to do the swap flagged in the rerun below. Hand-edited
  `output/bbraun-project-manager-2026-09-28-b/instance.yaml`: replaced
  Otsuka's `ot_launch` bullet with `ot_iv_licensing` (pm variant, copied
  verbatim from `master.yaml`) and updated `priority_order.otsuka` to match
  — same swap-B mechanic as the 2026-09-28 Lilly PSP precedent. Then
  `resume-gen validate` (clean) → `resume-gen render` (deterministic, no
  LLM): **20% (5/25)**, `infusion therapy` now covered, still 1 page, 0 lines
  free. Trade-off accepted knowingly: lost `ot_launch`'s scope/schedule/
  budget/Agile evidence for Otsuka in exchange for the `infusion therapy`
  keyword hit — the same "never trade a stronger bullet for a weaker one"
  judgment call the original agent made, just resolved the other way because
  the user explicitly wanted this term covered on this specific posting.
- **B. Braun rerun (`resume-gen --fast`) confirms the Otsuka content landed
  (2026-09-28).** `output/bbraun-project-manager-2026-09-28-b/` — still 16%
  (4/25), but `infusion therapy` is now a *selection gap* (bank has it, via
  `ot_iv_licensing`) not a *content gap*. Agent deliberately left it
  unselected — see What's next for the swap-B option if the user wants it
  in. Cost ~$2.32.
- **Thai Otsuka: IV solutions / parenteral nutrition + enteral-nutrition
  wording added to `master.yaml` (2026-09-28), for B. Braun coverage.** User
  asked to improve the B. Braun Project Manager coverage score
  (`output/bbraun-project-manager-2026-09-28/`, 16%, 4/25 — most of the other
  20 "missing" terms are JD prose boilerplate about B. Braun itself, not real
  requirements; the org-self-reference filter in `coverage.py` only catches
  structured headers, not this prose-style JD — noted as a known gap, not
  re-fixed here). Web search confirmed Thai Otsuka is a genuine head-to-head
  competitor: it manufactures IV solutions/parenteral-nutrition (its own
  plants) and enteral-nutrition medical foods (ONCE/TWINLINE/RACOL lines),
  which map directly to B. Braun's IV Fluids, Parenteral Nutrition, and
  Enteral Nutrition catalog lines. Confirmed scope with the user via two
  questions before writing (per [[raise-coverage-by-enriching-master]]):
  (1) their hands-on NPD work was the enteral-nutrition/medical-food line
  (ONCE/TWINLINE/RACOL) — same product line already described in
  `ot_launch`/`ot_clinical`, just missing the literal term; IV
  solutions/parenteral nutrition are licensed in from the wider Otsuka Group,
  not domestically developed, but the user did conduct domestic clinical
  research and build feasibility/P&L analysis for the board's licensing
  go/no-go decisions on those. (2) confirmed same product line, reword only.
  Changes: reworded `ot_launch` and `ot_clinical` (bd/pm/dm/general) to say
  "enteral-nutrition medical-food products" instead of generic "medical-food
  products" — no new facts, just the literal term; added new bullet
  `ot_iv_licensing` (bd/pm/dm/general) under Otsuka for the licensing
  clinical-research + feasibility/P&L work — genuinely new content, not a
  reword. Verified at the source: `iv solutions`, `parenteral nutrition`,
  `enteral nutrition` now all present in `coverage.master_segments()`.
  `pytest` 71/71 green; `resume-master-sync` run manually. **Not yet
  exercised on a fresh paid tailor run against the B. Braun JD** — worth a
  rerun to confirm the score climbs and the right bullets get selected.
- **No-em-dash rule extended to the resume prompt (2026-09-28).** The
  cover-letter prompt already banned em/en dashes and punctuation-hyphens
  (`prompts/tailor_cover_letter.md` §1.6); user asked for the same rule on
  the resume. Added as Absolute Rule 5 in `prompts/tailor_resume.md` §1,
  scoped to the Summary field only (the one field with real rewrite
  latitude — bullets/locked fields are copied verbatim from `master.yaml`,
  so a pre-existing dash there is out of scope and untouched), plus a
  matching self-check line in §8 "Before you finish". This is prompt-only
  (no mechanical enforcement in `validate.py`, matching how the cover-letter
  rule also relies on the LLM self-check rather than a hard validator gate).
  Not yet exercised on a live tailor run.
- **Lilly PSP Associate: manual swap-B to 48% (2026-09-28), no LLM spend.**
  After the `-d` paid run landed at 44% by trading `patient safety` for
  `government affairs` (page was already full), user asked to bring
  `patient safety` back instead of chasing `brands`. Applied the repo's
  existing swap-B mechanic (`prompts/tailor_resume.md` §6 / the 2026-09-12
  Apotex precedent): hand-edited `-d`'s `instance.yaml` — dropped
  `win_process_design` (contributed zero covered terms, safe cut) and added
  `ot_regulatory` back under Otsuka — then `resume-gen render` (deterministic,
  no LLM). Result: `output/lilly-psp-associate-2026-09-28-e/` — **48%
  (12/25)**, still 1 page, 2 lines free, validate-clean; all 11 prior covered
  terms retained plus `patient safety`. Only `support programs`/`brands`
  remain as selection gaps.
- **Theme-only-term selection-gap bug found + fixed on `lg_nlem`/`ot_nlem`
  (2026-09-28), same bug class as the 2026-09-12 Apotex incident.** Reran the
  Lilly PSP tailor after adding those bullets (see entry below) expecting
  `government affairs` to flip to covered — it didn't, still 44%, even
  though `lg_nlem`/`ot_nlem` WERE selected this time
  (`output/lilly-psp-associate-2026-09-28-c/instance.yaml`). Root cause:
  `government-affairs` was only ever written in the bullets' `themes:` list,
  never in any variant's actual text — `themes` feeds `master_segments()`
  (what counts as "in the bank" for gap classification) but never
  `instance_segments()` (what actually renders), so the term was
  structurally unable to ever flip to covered no matter which bullet got
  picked. Same mechanism as `lg_feasibility`/`trade-marketing` in the
  2026-09-12 Apotex log entry below. Fixed by rewording all 6 variants (bd/
  pm/general × 2 bullets) to literally say "government affairs" — truthful,
  since securing an NLEM listing means directly engaging Thailand's
  government reimbursement authority. Verified the fix at the source
  (`coverage.bigram_pairs()` on the reworded `pm` text now contains the
  stemmed `(government, affair)` pair); **not yet re-verified through a
  fresh paid tailor run** — `-c`'s `instance.yaml` predates this edit and
  its frozen text can't show the fix (instance text is baked at generation
  time, not re-derived from `master.yaml`). `pytest` 71/71 green;
  `resume-master-sync` run.
- **`master.yaml` real content added (2026-09-28): NLEM listing work at LG
  Chem + Thai Otsuka.** User volunteered, unprompted by any specific gap
  term, that they'd actually done patient-support-program-adjacent work in
  Thailand at both companies: assessing which national healthcare-coverage
  scheme a product fit, then pushing it onto Thailand's National List of
  Essential Medicines (NLEM) for government-subsidized reimbursement.
  Confirmed via two clarifying questions before writing anything (per
  [[raise-coverage-by-enriching-master]]): outcome was a **confirmed
  listing** (not just an attempt), and the work was **the same activity at
  both employers** (not two different scopes). Added new bullets `lg_nlem`
  (LG Chem) and `ot_nlem` (Thai Otsuka), bd/pm/general variants, themes
  `[market-access, reimbursement, government-affairs,
  patient-support-programs, healthcare-policy, patients]`. Verified against
  the Lilly PSP Associate instance: `government affairs` moved from
  *content gap* (bank had nothing) to *selection gap* (bank has it now,
  just not yet chosen in that already-rendered instance) — content-gap
  count 12→11. `pytest` 71/71 green; `resume-master-sync` run manually to
  push to the out-of-repo backup. **Not yet exercised on a fresh paid tailor
  run** — the new bullets exist in the bank but no live `resume-gen` pass
  has tried selecting them yet; worth watching the next real PSP/market-
  access-flavored posting (or a deliberate rerun) to confirm they actually
  get picked and the score climbs past 44%.
- **Lilly PSP Associate coverage raised 19%→44% (2026-09-28) via truthful
  rephrasing + a `coverage.py` scorer fix, not fabrication.** User asked to
  raise coverage on `output/lilly-psp-associate-2026-09-28/`. Two moves:
  1. `master.yaml` rewording of 5 already-true bullets (no facts/metrics/
     scope changed, per `authoring_rules`'s rephrasable-connective-wording
     allowance): `lg_patient_access` (bd/pm/general) "patient-access/support
     programs" → "market-access and patient-support programs"; `ot_regulatory`
     (bd/pm/general) now names "patient safety" explicitly alongside the
     pharmacovigilance/labeling work it always described; `ot_access`
     (bd/pm/general) "secured primary distribution" →
     "secured primary market access and distribution"; `lg_intelligence`
     (pm/general) "portfolio" → "portfolio of brands"; `win_retention` (pm)
     "managing the account relationship" → "managing the customer experience".
     Reran the paid tailor stage (`output/lilly-psp-associate-2026-09-28-b/`,
     opus, ~$4) to confirm: 19%→40% (5→10/25), all 5 target terms (`market
     access`, `patient support`, `patient safety`, `customer experiences`,
     `experiences`) newly covered.
  2. Found + fixed a real `coverage.py` bug while explaining a gap term to
     the user: "project management" was listed as a *content gap* even
     though it's literally on the resume twice (`M.S. Project Management`
     degree, `Project Management Professional (PMP)` certification) — because
     `instance_segments()`/`master_segments()` never read `education`/
     `certifications` at all, only summary/experience/highlights/skills.
     Added degree/institution/detail and certification-name harvesting to
     both functions. Verified: recomputing coverage on the same `-b` instance
     went 40%→44% (10→11/25) with `project management` now correctly
     covered, and confirmed live through the actual containerized pipeline
     (`resume-gen render`, not just the bare script) after a Docker rebuild.
     Full `pytest tests/ -q`: 71/71 green, no regressions.
  Remaining gap on this posting (13 terms: `PSP`/`PSP vendor`/`PSP strategy`/
  `Lilly Canada`/`existing PSP`/`benefit program`/`business units`/
  `government affairs`/etc.) is genuine — Lilly/PSP-industry-internal jargon
  the user has no real work history for — correctly left alone per
  [[raise-coverage-by-enriching-master]]. Also 2 selection-gap terms
  (`support programs`, `brands`) still in master but not selected this run —
  not chased, diminishing-returns territory.
- **Cover letter prompt: no em dashes / dash-as-punctuation (2026-09-28).**
  User asked flat out for cover letters to stop using em dashes and hyphens
  as sentence-level punctuation (the "—" and "- " habit that reads as
  AI-generated). Added a hard rule to `prompts/tailor_cover_letter.md` §1
  (new item 6) plus a matching line in the §4 pre-commit voice checks.
  Compound words ("data-driven") and real date ranges are still allowed —
  only the dash-as-pause usage is banned. Prompt-only edit, nothing to
  render/test/rebuild for. **Verified same day**: found 6 em dashes in the
  existing `output/uhn-project-manager-2026-09-25/cover_letter.yaml`
  (written before this rule existed), rewrote them out with commas/plain
  prose (no facts/metrics touched), re-rendered — still 1 page, valid.
- **`coverage.py` employer-self-reference exclusion built (2026-09-28).**
  Follow-up to the UHN entry below: the scorer was ranking the hiring org's
  OWN name/department/site/admin-metadata into its top-25 key terms, which
  structurally capped every score below 100% for reasons unrelated to resume
  quality (no truthful resume has "University Health Network" on it before
  working there). New `_org_self_reference()` in `coverage.py` drops these
  before ranking, using ONE signal: structured "Label: value" header fields
  (`Department:`, `Site:`, `Company:`, `Closing Date:`, etc. — the label
  disambiguates the value unambiguously, common in ATS-exported postings
  like Workday/iCIMS and this repo's UHN fixture).
  A second signal (acronym defined in parens near the posting's
  self-introduction, e.g. "The Foo Bar Network (FBN)") was tried and
  **deliberately dropped** after live-testing surfaced two real false-positive
  classes on this repo's own fixtures, both worth remembering before anyone
  re-attempts that signal:
    1. On `tests/fixtures/jds/project-manager.txt` (a Toronto real-estate PM
       posting), "Corporate Real Estate Management (CREM)" is simultaneously
       the department's proper name AND the literal job domain the posting
       screens for — stripping "real estate" as an org name also erased the
       actual skill. Narrowing to acronym-only (not the expanded phrase)
       fixed that case but broke the next one.
    2. With no early heading to bound the search, the acronym-only version
       swept up genuine finance acronyms mentioned deep in Qualifications
       ("Discounted Cash Flow (DCF)", "Net Present Value (NPV)") on the same
       fixture — there's no syntactic way to tell "the org's own acronym"
       from "an acronym for the skill being screened for" in free prose.
  The field-based signal has its own version of this same trap and needed
  two live-caught fixes before it was safe:
    - `Reports to:` was in the field-label list; its value is a JOB TITLE
      (the reporting line), not an org name, and on the UHN posting it's
      literally "Senior Project Manager" — the single most important phrase
      a PM resume should say. Absorbing it wiped every project/manager
      keyphrase from the run (coverage regressed 53%→30%) and let unrelated
      EEO/hiring boilerplate ("criminal record", "equal opportunity") rise
      into the vacated slots instead. Removed from the label list.
    - Multi-word field values ("Department: UHN Connected Care") were
      absorbed word-by-word as unigrams, so standalone "care" — ordinary
      healthcare-domain vocabulary used correctly elsewhere on the resume —
      got silently excluded too. Fixed: a field's constituent words are only
      excluded as an exact adjacent BIGRAM ("connected care"), never as
      individual unigrams, unless the whole field value is a single token
      (e.g. a bare "UHN") that's unambiguous on its own.
  Net result on the UHN run: same 53% (14/25) as the manual master.yaml
  edits below achieved, but now via general infrastructure — re-verified via
  `resume-gen render`, full `pytest` (71/71, no golden-snapshot drift on the
  real-estate/finance fixtures), Docker rebuild.
- **UHN Project Manager run raised 37% → 53% coverage (2026-09-28), by
  scorer-accuracy fixes + genuine content, not gaming.** Live example of the
  "raise coverage by enriching master.yaml" strategy on a real low-coverage
  run (`output/uhn-project-manager-2026-09-25/`). Changes, all re-verified
  live via `resume-gen render` + full `pytest` + Docker rebuild:
  - `coverage.py`: new `_SYNONYMS` fold (`interest-holder`/`interestholder`
    → `stakeholder`) — a genuine false-negative fix (DEI-preferred term some
    healthcare/public-sector JDs use for the same concept as "stakeholder",
    which the bank already says extensively), same category as the existing
    bigram-adjacency/compound-token fixes, not JD-specific.
  - `coverage.py`: added `skill` to `_STOPWORDS_RAW` (same class as the
    existing `ability` — a generic category noun, not a skill itself) and
    `recruitment` to `_BOILERPLATE` (hiring-process scaffolding, same class
    as `duties`/`candidate`/`applicant`).
  - `master.yaml`: reworded `ot_launch` (pm variant) to say "through the
    full project lifecycle" and reworded `ot_access` (pm variant, now
    "Applied communication strategies to align stakeholders throughout the
    project...") — both truthful precision edits to *already-selected*
    bullets (confirmed with user: this NPD role genuinely ran end-to-end),
    not new fabricated content.
  - Swapped `win_process_design` out of the UHN instance to reclaim the ~3
    lines the above added, keeping the render at 1 page (2 lines to spare).
  - Remaining content_gap at the time was the employer's own name/site/team
    names plus posting-field noise — genuinely unaddable without fabricating
    that the candidate worked there. The "strip the employer's own proper
    nouns" idea flagged here as future work was built same-day — see the
    entry above.

- **`coverage.py` bigram-adjacency fix (2026-09-25).** See What's next (4) —
  a multi-word JD phrase now has to actually appear adjacent somewhere on the
  resume/master to score as covered, not just have both words present
  anywhere. Closes the exact false-positive class the 2026-07-28 A/B
  surfaced. Live-reverified on the Abbott fixture, regression-tested, Docker
  image rebuilt.
- **Cross-profile variant lever written into the tailoring prompt
  (2026-09-25).** See What's next (3) for the full writeup — `prompts/
  tailor_resume.md` §2 now implements the anchor-with-exceptions rule the
  2026-07-28 A/B argued for (deviate from the dominant profile's variant
  only for a genuine JD-required fact, never to chase the coverage score),
  plus a new `cross-profile-swap` category in §7's `omitted.md` spec. Not
  yet exercised on a live run — no paid run spent purely to test prompt
  wording; watch the next real `resume-gen <jd>`.
- **Duplicate-JD warning click-through verified (2026-09-25).** See What's
  next (0a) for the full writeup — 409 path, `force=1` retry, and the Drafts
  link all confirmed against the real running service, with one minor UX
  caveat noted (no visual highlight of the matched draft).
- **`coverage.py` compound-token tokenizer fix (2026-09-25).** See What's next
  (2) for the full writeup — hyphenated/closed compounds now match their
  split-word equivalents across the JD/resume/master boundary. Live-verified,
  regression-tested, Docker image rebuilt.
- Core pipeline (Phases 0–4): `master.yaml` content bank, AI tailoring prompt,
  deterministic validator/renderer (PDF + DOCX), `resume-gen` one-command
  launcher, Docker packaging. Live end-to-end run verified.
- Phase 4.5 quick wins: stemmer bug fix, CI (`pytest` + `docker build` on
  push).
- Phase 5 (eval harness): `resume-gen eval <jd> [--judge]` compares
  model/effort settings side-by-side. **Run live 2026-07-28** on two JDs.
  Low-match `jd.txt` (3 configs): identical output across all tiers — model
  changed only cost/speed. High-match `jd_highmatch.txt` (`--judge`): Opus/high
  made a better selection (blind judge 19 vs 16). **Outcome shipped:** kept
  Opus/high default, added `--fast` (Sonnet 5/medium) for routine/bulk/low-match
  runs, dropped Opus/medium (worst value). See `resume-gen` model note + Log.
- Phase 6 (content-gap digest): `resume-gen gaps` aggregates unmatched JD
  terms across past runs into `output/gap_digest.md`. Fully tested (6 tests,
  synthetic fixtures).
- Phase 7 (application tracker): skipped — already exists as a separate
  local service; the web UI already integrates with it.
- **Model upgrade Opus 4.8 → Opus 5 (2026-09-24)**: `claude-opus-5` verified
  live (resolves, self-identifies correctly) and confirmed same list price
  ($5/$25 per 1M) as Opus 4.8 via the claude-api skill. Swapped as the default
  "best" tier in `resume-gen`, `web/app.py` TIERS, `scripts/eval_run.py`
  (`_DEFAULT_B` + judge call); added a `claude-opus-5` row to
  `scripts/session_cost.py`'s pricing table (kept the `claude-opus-4-8` row —
  still resolves, may still show up in old transcripts). Updated prose in
  README/TECH_SPEC/web/README to match. Left historical records (this file's
  older Log entries, `TODO.md`'s completed `[x]` item, `tests/test_eval_run.py`'s
  label-derivation test which just needs *a* valid model string) alone. Docker
  image rebuilt (scripts/ changed). Full test suite green (65 passed).
- **Concurrent web-UI runs enabled (2026-09-24).** The web UI was hard-capped
  at one generation at a time because two things raced under concurrency:
  `web/app.py` found "the new output folder" by diffing `output/` before/after
  a run, and `scripts/session_cost.py` picked "the newest transcript file" in
  `~/.claude/projects/<cwd>/` by mtime. Both are now per-run instead of
  shared-state guesses: new `scripts/run_and_capture.py` mirrors a `claude -p`
  child's stdout live while reading THAT run's own `sessionId` and its
  `output/<slug>/` (off its own tool-call inputs) into a small `--info-file`;
  `resume-gen`'s `run_claude_and_log()` uses it instead of
  `ls -dt output/*/ | head -1` for the AUTO outdir, and passes
  `--session-id` to `session_cost.py`, which now opens `<session_id>.jsonl`
  directly (transcripts are literally named by session id) instead of
  mtime-sorting — falls back to the old mtime heuristic only when no
  session id is available (manual/back-compat CLI use). `web/app.py`'s
  narrator (`make_narrator()`/`_hunt_slug`) does the equivalent for the UI's
  own slug attribution, replacing the `output/` diff (kept as a last-resort
  fallback only if the stream never mentions a slug). With both races closed,
  `_run_lock` became `threading.Semaphore(RESUME_WEB_CONCURRENCY)` (env var,
  default 2) instead of a single `Lock`. Unit-verified (session-id lookup
  ignores a newer sibling transcript; slug-hunt regex tested via `\boutput/`
  boundary, not `/`-anchored, so it also matches mid-string like "instance
  output/slug/x.yaml"); full suite green (65 passed). **Live-verified
  2026-09-24 — see What's next (00) for the concurrent-run smoke test and the
  follow-on `SESSION_HANDOFF.md`-race hardening.**
- Content additions to `master.yaml`: Thai Festival Toronto PR internship
  (pinned as always-include anchor), York University FinTech TA role
  (relevance-gated).
- **`master.yaml` restored (2026-07-28)**: recovered the genuine original from
  Claude Code session transcripts (`~/.claude/projects/.../*.jsonl`) — 7 roles,
  25 bullets, 80 variants, full `dm` angle, plus `authoring_rules`/`profiles`/
  `projects`. This is the real thing, not a reconstruction; supersedes the
  earlier output-mined stopgap. See Log. Also: an out-of-repo auto-synced backup
  now exists — see [[never-delete-master-yaml]] and `CLAUDE.md` working rules.
- **Web UI redesign (2026-07-28)**: `web/templates/index.html` rebuilt as a
  two-column working screen (paste box on top, five named steps instead of a
  raw log, file list with page count/size, right rail with JD coverage / page
  fit / cost, collapsible agent log, Drafts tab). `web/app.py` gained the
  metric readers behind it (`_page_count`/`_coverage`/`_cost`/`_run_meta`,
  `GET /drafts`) and a `?tier=` switch (`best` = Opus/high, `fast` =
  Sonnet/medium) — the page has to set the model itself because
  `RESUME_GEN_CLAUDE_FLAGS` overrides the launcher's own tier. Same palette,
  same routes otherwise.
- **Phase 8 done (2026-07-28)**: repo is now portfolio-publishable without PII.
  `RESUME_GEN_MASTER` env indirection (default `./master.yaml`), fictional
  `master.example.yaml` + `docs/sample/` rendered sample, `tests/test_example_master.py`,
  README privacy/"try it" polish. Real bank stays git-ignored. See Log + `TODO.md`.
- **2026-07-24 security incident, resolved same day**: the real (private)
  `master.yaml` had been force-added and pushed to this public GitHub repo
  across 4 commits (`ad28b68`, `8483748`, `6e7a5e9`, and present in `46a65cb`),
  exposing the user's name, phone, email, and full work history. Remediated:
  rewrote `origin/main` history to strip `master.yaml` from every commit
  (preserving the legitimate non-master.yaml changes in those commits — the
  thaifest-anchor logic and the `gaps` digest feature both survived), force-
  pushed the clean history, and verified via a full commit-tree walk that no
  trace of `master.yaml` remains anywhere in history. `.gitignore` was also
  anchored to `/master.yaml` (root only) so it stops accidentally hiding
  synthetic test fixtures named `master.yaml` (a real bug that broke CI) —
  note this anchor does **not** prevent a deliberate `git add -f`, which is
  how the exposure happened in the first place; see `CLAUDE.md`'s working
  rules.
  - **Still open, and not this repo's to fix**: the user should make
    the GitHub repo private (github.com/JJoopjip/ai-resume-generator/settings)
    as the real backstop — force-pushing doesn't erase clones/caches made
    during the exposure window. Flag this if it comes up; don't assume it's
    done.
- **`coverage.py` requirement-level weighting (2026-08-27)**: JD terms are no
  longer scored as flat pass/fail. `extract_keyphrases` now classifies each
  term as `mandatory`/`preferred`/`excluded`/`neutral` by scanning cue phrases
  ("required"/"must have" vs "preferred"/"nice to have"/"a plus" vs "not
  required") on the same sentence, with section-heading inheritance so a
  "Nice to have:" bullet list tags all its items even split across lines.
  `coverage_report`'s score is now a weighted covered/total (mandatory=1.0,
  preferred=`PREFERRED_WEIGHT`=0.65, excluded=0.0/dropped from scoring and gap
  lists entirely, neutral=1.0 unchanged). `render_markdown`'s gap lists tag
  preferred-only misses with "(preferred)". 7 new regression tests in
  `tests/test_coverage.py`. User's explicit ask (French example): don't score
  a language at all if the JD doesn't ask for it, weight it down
  proportionately (not a flat 50%) if merely preferred, only score it fully
  if it's a hard requirement. This generalizes to any JD term, not just
  language. `master.yaml` untouched.
- **Web UI: duplicate-JD guard (2026-08-28)**: `POST /generate` now checks the
  pasted JD against every past `output/<slug>/job_description.txt` (normalized
  whitespace/case match) before starting a paid run. A match returns 409 JSON
  (`_find_duplicate_jd` in `web/app.py`) instead of plain text; the frontend
  (`web/templates/index.html`) shows which draft it matches (slug, date,
  coverage%) with a "View it in Drafts" link and a "Generate again anyway"
  button that retries with `&force=1`. Matching is JD-text only — no
  company-name extraction, since the company isn't known until after the
  agent picks the output slug. Discussed with user first (text-match vs
  company-name, warn-vs-hard-block); user chose text-match + warn-with-
  override. Verified via a standalone `_find_duplicate_jd` smoke test and
  `pytest tests/ -q` (65/65 still pass — no existing web/ tests). **Not yet
  exercised through the actual browser UI** — worth clicking through once on
  a real re-paste to confirm the warning/override wiring end to end.
- **Selection-gap summary nudge (2026-08-17)**: added §4 guidance to
  `prompts/tailor_resume.md` — before finalizing the summary, check the JD's
  top terms against near-misses (present in a sibling profile's summary
  variant or elsewhere in `master.yaml`, just phrased out of the chosen one)
  and prefer working them in over losing them to a rewrite. Applies to both
  tiers (`--fast` only swaps model, not prompt). Verified live on
  `output/sentrex-stakeholder-partnerships-lead-2026-08-17/instance.yaml`:
  reworded the `bd` summary to keep "industry" (present in `sum_dm` for the
  same fact) → JD coverage 32%→40% (8→10 of 25 terms), re-rendered, still 1
  page (~1 line free). See Log.
- **`master.yaml` content enrichment (2026-09-12)**: added 7 new bullets across
  Winnergy/LG Chem/Otsuka to close recurring content_gaps found across pharma/
  healthcare BD+PM postings (`resume-gen gaps` regenerated first — the checked-in
  `output/gap_digest.md` was stale, only 5 old non-pharma runs; now 64). New:
  `win_pricing` (finance-partnered feasibility/P&L, AVA self-test kit pricing,
  sales forecast, team incentive), `win_gtm_channels` (co-owned new-indication
  launch with marketing, full channel mix: TikTok/IG/YouTube/FB + billboards/TV
  + modern-trade POS), `win_process_design` (mapped clinic/hospital workflow →
  designed consumer self-test process with anonymized result delivery, iterated
  post soft-launch — continuous-improvement content), `lg_feasibility`
  (feasibility/P&L for pipeline expansion incl. orphan drugs, generic on
  specific therapy areas per user's request), `lg_patient_access` (patient
  segmentation across Thai payer tiers — universal coverage/social security/
  government officers/private insurance — extended into patient-access/support
  program design), `ot_feasibility` (feasibility/P&L for new-product-dev
  go/no-go). Also reworded `lg_sourcing` ("supply partners" → "supplier
  partners" + `supplier` theme) and `win_b2c` (+"trade-marketing" theme/wording)
  — same real work, JD-aligned vocabulary, no new facts. Every fact confirmed
  with the user via clarifying questions before writing (per
  [[raise-coverage-by-enriching-master]] — enrich, never game the scorer).
  `pytest tests/ -q` 65/65 pass after each edit; `resume-master-sync` run
  manually after each write. **Not yet exercised against a live JD** — user is
  targeting a general pharma BD/PM role but hasn't supplied a specific posting
  yet; next agent should run `resume-gen` against it once given and confirm the
  new content actually lifts coverage past the prior 24–44% pharma ceiling.
- **Exercised against Apotex JD (2026-09-12) — found + fixed a real bug in the
  new content, then proved the swap mechanic works.** Ran `resume-gen` against
  the existing `output/apotex-trade-relations-2026-09-10/job_description.txt`
  → new run `output/apotex-trade-relations-2026-09-12/` landed at the same 36%
  as the original; none of the new bullets were auto-selected (page was already
  at 0 lines free). **Bug found:** `lg_feasibility`/`ot_feasibility`/`win_b2c`
  had JD terms ("business case", "trade relations") only in `themes` (which
  feed `master_text`/selection_gap) or via a hyphenated compound token
  ("trade-marketing" tokenizes as one token, not "trade"+"marketing") — neither
  renders on the actual resume, so selecting those bullets as originally
  worded would never have flipped the score. Fixed by rewording the visible
  `bd`/`pm`/`dm`/`general` text of `lg_feasibility`, `ot_feasibility`, and
  `win_b2c` to contain the literal words. Then manually built
  `output/apotex-trade-relations-2026-09-12-swapB/` (swapped `lg_xfn_kpi` →
  `lg_feasibility`, same role) via `resume-gen render` (no LLM) → **40%**
  (9→10/25), still 1 page, still 0 lines free — both "trade relations" and
  "business cases" (literal JD-title words) moved from gap to covered.
  `-swapC/` added two more same-logic swaps (`win_b2b`→`win_pricing`,
  `ot_access`→`ot_feasibility`) → still 40%, no further gain (their vocab
  doesn't overlap this JD's remaining top-25 terms) — a real negative result,
  useful as a diminishing-returns signal. All 4 apotex-trade-relations-* output
  folders kept side by side per user's explicit "don't replace old files, I
  want to compare" instruction.
- **`prompts/tailor_resume.md` §6 Exit-0 rewritten (2026-09-12) to encode the
  swap-B mechanic into the automated overflow loop**, so future runs don't
  need a human to do this by hand. Previously the only sanctioned move was
  "add an omitted bullet if `lines_free` > 0" — which never fires on a full
  page (the common case). Now two moves, in order: (1) add if room exists,
  (2) **replace** a same-role weaker-fit bullet with a stronger one if
  `lines_free` is 0 — same-role keeps the core-role floor-protection rule
  safe and keeps line-count roughly stable. Also added an explicit warning
  (from the bug above): verify the JD term's literal words are in the
  candidate bullet's *rendered* text, not just its `themes` or another
  profile's variant, and confirm the term actually lands in `covered` after
  re-rendering — revert if not. Capped at 2 extra re-renders beyond the
  existing 5-attempt overflow cap. **Not yet exercised on a live agent run**
  (only manually walked through the equivalent steps) — worth watching the
  next real `resume-gen <jd>` run to confirm the agent actually follows the
  new replace-move wording instead of just the old add-only path.
- **`master.yaml` summaries de-duplicated (2026-09-12)**: all 4 `summaries`
  entries (`sum_bd`/`sum_pm`/`sum_dm`/`sum_general`) ended with a
  "M.S. Project Management, Northeastern (GPA 3.9)[, ...]; PMP certified"
  clause fully restating locked, always-rendered Education/Certifications
  content — pure restatement, costing ~1 line on every resume for zero
  coverage gain (checked: "PMP", "Northeastern", "M.S. Project Management"
  all still appear verbatim via Certifications/Education regardless).
  Trimmed all 4 to just "PMP certified." (or nothing, for `sum_pm` which
  already opens "PMP-certified project manager..."), except `sum_pm` also
  keeps "Brings a focus on AI-enhanced project delivery" — the one non-
  redundant claim in that clause, not stated anywhere else in the bank.
  User confirmed skills-section keyword overlap with bullets is fine/expected
  (real ATS behavior, not wasteful) and should NOT be trimmed — only the
  summary/Education overlap was the actual problem. `pytest` 65/65 pass;
  synced. **Not yet exercised on a live render** — worth confirming the
  shorter summaries still read naturally on the next real run.

- Locations toggle: per-job/education locations are omitted from the rendered resume by default (header location kept). Opt in with `--locations` / `RESUME_GEN_LOCATIONS=1` / web "Include work locations" checkbox. Applied at render time in `generate_resume.cmd_render` via `render_pdf.strip_locations`; validate/coverage unaffected. **Docker image must be rebuilt** (not done — Docker was down).

## What's next

- (2026-12-13) Run one fresh tailor run to confirm the agent backfills the freed ~2 lines and no longer emits `highlights`. Possible follow-up: two-column strip for Skills/Languages to free more space; trim summary to positioning only (see Thailand dedup).
Highest-leverage remaining items:

- (2026-12-13) Optional: automate duplicate-content lint + a Thailand `meta` override so the th bank can't drift; the web UI has no Thailand option yet.

0. **Resume refinement follow-ups (optional).** Step 9 DONE 2026-10-13
   (see Log). Open: (a) the tailor wrote an unbacked "scope, schedule, and
   budget" summary claim despite the §8 self-check (hand-fixed in the Lilly
   instance); consider a stronger prompt rule or a validator warning for
   summary terms with no selected bullet behind them. (b) The paid run picked
   7 bullets for 40% coverage; the hand-built preview fit 9 for 52%, because
   it chose shorter bullets (ot_trials, ot_regulatory, win_retention,
   boots_frontline) over long ones (ot_launch, win_process_design). Consider
   telling §6 overflow to prefer short on-topic bullets before long ones.
   (c) User still has to check 5 course titles against the transcript
   (REFINEMENT_QUESTIONS.md Q12).

1. **Decouple runs from the HTTP connection (top priority, user-hit daily on
   phone).** `POST /run` starts the pipeline in a background thread, log goes
   to a buffer/file keyed by run id; page polls `GET /run/<id>?from=<offset>`
   and stores the run id in localStorage to reattach after Safari resumes.
   Apply to the cover-letter route too; don't delete the JD temp file until
   the subprocess exits. Until then: keep Safari foregrounded during runs.
   PARTIAL FIX 2026-10-13 (b764a06): a dropped client no longer HANGS the
   run (emit() used to re-raise BrokenPipe, the stdout pipe stopped draining,
   and the child blocked forever; 3 runs had been stuck 3-4 days). The run now
   finishes in the background, but the page still can't reattach to it, so
   the user has to look in output/ afterwards. Reattach is still open.

00000000. **DONE (2026-09-28).** Manual swap-B applied — see What's done.
   `output/bbraun-project-manager-2026-09-28-b/` now sits at 20% (5/25),
   1 page, 0 lines free, validate-clean. Remaining gaps on this posting are
   almost entirely B. Braun's own company-boilerplate n-grams (`braun
   medical`, `sharing expertise`, `compensation`, etc.) — not real skills to
   chase; see the coverage.md note about the org-self-reference filter not
   covering prose-style JDs (item below). Only remaining real selection gap
   is `areas` (generic, low-value). Nothing further queued here.
0000000. **DONE (2026-09-28), re-run confirmed content landed, selection
   didn't (correctly) — superseded by the swap-B item above.** Reran
   `resume-gen --fast` against the B. Braun JD →
   `output/bbraun-project-manager-2026-09-28-b/`. Confirmed the `master.yaml`
   additions took effect: `infusion therapy` moved from "missing — not in
   your master.yaml" (content gap) to "missing — in your master.yaml, not
   selected" (selection gap) in `coverage.md`. Score stayed 16% though —
   `omitted.md` shows the agent explicitly considered `ot_iv_licensing` for
   this term but the Otsuka page-space was already down to its single
   strongest bullet (`ot_launch`, best scope/schedule/budget/Agile match);
   swapping would have traded a stronger bullet for a weaker one on a
   zero-free-lines page, so it correctly left it out per §6.
000000. **SUPERSEDED by the item above — folding in for history.** Original
   plan: rerun `resume-gen` against `output/bbraun-project-manager-2026-09-28/
   job_description.txt` (or a fresh B. Braun posting) and confirm coverage
   climbs above 16% and the new bullets actually get selected, not just
   present in the bank.
00000. **DONE (2026-09-28), prompt-only.** No-em-dash rule added to
   `prompts/tailor_resume.md` (mirrors the cover-letter rule). Watch the next
   live resume tailor run's Summary output to confirm the model actually
   honors it; if it slips through, consider whether it needs a mechanical
   check in `validate.py` like the cosmetic-fold logic already there, rather
   than relying on the LLM alone.
0000. **DONE (2026-09-28).** Employer-self-reference exclusion built in
   `coverage.py` (`_org_self_reference()`, structured-field signal only).
   See What's done for the full writeup, including two false-positive
   classes caught and fixed live before landing. Possible follow-up, not
   started: a prose-based signal for postings that DON'T use a structured
   "Label: value" header block (this repo has no fixture like that yet to
   test safely against) — the two prose heuristics tried here were both
   unsafe, so a next attempt needs a materially different approach, not a
   tighter version of the same one.
000. **DONE (2026-09-25).** The two test rows the concurrency live-test
   auto-created in the application tracker (app_id 19 Zylotech, app_id 20
   Marrow & Finch) are deleted — user explicitly asked for it, so the earlier
   permission-classifier block no longer applies. Confirmed both gone (GET on
   either id now redirects to `/`; neither appears in the tracker's listing).
00. **DONE + live-verified (2026-09-24).** Concurrent web-UI runs: fired two
   real overlapping `/generate?tier=fast` requests (different JDs) at the
   running service — both ran as fully separate process trees, each landed in
   its own correct output folder with the right JD content (no cross-
   contamination), each `cost.json` got its own correctly-matched
   `session_id`. Then found and closed a second race in the same area: two
   concurrent runs' headless agents were BOTH hand-editing
   `SESSION_HANDOFF.md` per CLAUDE.md's blanket hygiene rule — a classic
   lost-update risk (this time both edits happened to survive, not
   guaranteed). Fixed: `scripts/append_handoff_log.py` now appends the
   automated run's Log line deterministically under a real `flock`
   (`.session_handoff.lock`), and the agent's TASK explicitly tells it not to
   touch that file itself (CLAUDE.md documents this narrow carve-out).
   Stress-tested 20 truly concurrent invocations of the appender against one
   file — zero lost entries, zero corruption (atomic temp-file + `os.replace`
   throughout). Also hardened slug-picking itself: the agent's TASK now
   retries with `-b`/`-c`/... if its chosen `output/<slug>/` already exists,
   closing the (rare, same-day-same-company-role) case where two concurrent
   runs could otherwise pick the identical slug and overwrite each other's
   files. Live-verified end to end with a real `resume-gen --fast` run: the
   agent's transcript shows zero Write/Edit calls on `SESSION_HANDOFF.md`,
   and the appender's line landed with correct metrics (1 page, 16% coverage,
   $1.47, sonnet). `RESUME_WEB_CONCURRENCY=2` left as the default — no
   evidence yet that it needs to scale with cores/Docker capacity; revisit if
   `output/` render collisions or Tectonic-cache contention show up at higher
   settings. `pytest` 65/65 green throughout.
0. **§6 core-role floor-protection fix (2026-09-10) — exercised live twice on
   2026-09-11 (LHSC + Apex), held both times.** Both overflowed 2 pp (~12 lines
   over) and trimmed back to one page while keeping every core role
   (winnergy/lgchem/otsuka) at ≥1 bullet + its dates, dropping `server` first per
   §6 (see Log). Two data points; keep an eye on future deep-overflow runs but no
   known defect remains here.
0a. **DONE, with one caveat (2026-09-25).** Verified against the running
   `resume-generator.service` at :5000 (real production data, no synthetic
   JDs this time). Couldn't get a true rendered-browser screenshot — this
   sandbox lacks the system libs a headless Chromium needs
   (`libnspr4.so` etc.) and has no `sudo` to install them
   (`playwright install-deps` fails: "sudo: a terminal is required to
   authenticate") — so this is the deepest verification available here: the
   real HTTP flow the browser's JS drives, plus a read of that JS against the
   real payloads it received.
   - **409 JSON path**: confirmed. Re-submitting an existing draft's exact
     `job_description.txt` returns `HTTP 409` with
     `{"duplicate": true, "slug", "modified", "coverage_pct"}`. Traced
     `renderDuplicateWarning()` against that exact payload — renders "You
     already generated a résumé for this exact job description —
     **pharmamedica-projectmanager-2026-09-24**, Sep 24, 11:23 PM (30%
     match). View it in Drafts or [Generate again anyway]" correctly.
   - **`force=1` retry**: confirmed live, not just read. Fired the identical
     request with `&force=1` at the real running service — it skipped the
     409 and genuinely launched the pipeline (`resume-gen` →
     `run_and_capture.py` → `claude -p --model claude-opus-5 --effort high`,
     real subprocess tree observed via `ps`). Killed it deliberately within
     ~2s (before it wrote anything or spent meaningful tokens) once
     confirmed live, purely to avoid burning real cost on a smoke test — no
     output folder was created, semaphore slot confirmed released
     afterward (a follow-up request got the correct 409-duplicate, not a
     409-busy).
   - **"View it in Drafts"**: `GET /drafts` confirmed to include the
     matched slug with correct fields. **Caveat found while reading the
     JS**: the click handler (`web/templates/index.html` ~line 626) only
     does `showView("drafts")` + reload the list — it does NOT scroll to or
     visually highlight the specific matching entry. "Shows the match" is
     true only in the loose sense that it appears somewhere in the
     (newest-first) list, not that the UI points at it. Minor, not a bug —
     just don't expect a highlight if you click it.
   - Also worth noting: `claude-opus-5` is confirmed the actual model
     string still in live use for the "best" tier (matches the 2026-09-24
     model-upgrade note above), even though a recent real run's `cost.json`
     logged `claude-opus-4-8` as the model id — both are in circulation;
     not a bug, just worth knowing both strings can appear.
1. **Phase 5 — DONE + decided + shipped (2026-07-28).** Two evals settled the
   model default. Low-match JD (`jd.txt`): all tiers produce identical output →
   Opus/high wasteful there. High-match JD (`jd_highmatch.txt`, `--judge`):
   Opus/high made a measurably better selection (blind judge 19 vs 16; kept a
   quantified bullet Sonnet/medium dropped). **Decision: keep Opus/high as the
   default; added a `--fast` flag (Sonnet 5/medium) for routine/bulk/low-match
   runs; Opus/medium not offered (worst value).** Implemented in `resume-gen`
   (arg pre-scan + tier block), README, TECH_SPEC §6. No open follow-ups here.
   Reports: `output/eval-run{1,2}-*-2026-07-28/`, `output/eval-jd_highmatch-2026-07-28/`.
2. **DONE (2026-09-25) — `coverage.py` tokenizer fix.** `tokens()` now emits a
   hyphen/slash-joined compound ("modern-trade") both whole AND split into its
   parts ("modern-trade", "modern", "trade"), additively — the whole-token
   form is never removed. Plus a small `_CLOSED_COMPOUNDS` lookup (currently
   just `"healthcare": ("health", "care")`, add more as real gaps turn up) for
   compounds with no separator to split on. `extract_keyphrases` (the JD-side
   ranking) was deliberately left untouched — it builds its own token arrays
   directly rather than through `tokens()`/`token_set()` — so the keyphrase
   golden snapshots (`tests/fixtures/keyphrases/`) did NOT move; no regen
   needed, contrary to the original note below. Re-verified against
   `output/abbott-associate-product-manager-2026-07-28/`: 14/25 → 17/25 (the
   codebase has moved since the original 8/25→12/25 note — master.yaml and
   requirement-level weighting both postdate it — but the fix's own effect is
   isolated and confirmed: exactly 3 newly-covered terms, "health care",
   "medical devices", "product lines", all genuine matches, zero spurious
   ones). Added 3 regression tests to `tests/test_coverage.py` (the hyphen↔
   split-words direction, the healthcare closed-compound fold, and an
   additive-not-replacing guard). `pytest` 68/68 green (65 + 3 new). Docker
   image rebuilt (`scripts/` changed).
   <details>
   <summary>Original proposal (2026-07-28), superseded by the above</summary>

   Hyphenated/closed compounds are single tokens, so real matches score as
   misses and one ("medical devices") is wrongly reported as a *content* gap.
   Proposed: in `token_set()`/`tokens()`, emit a compound both whole and split
   on its internal punctuation ("market-share" → market-share, market, share),
   and add a closed-compound fold so "healthcare" also yields health+care.
   JD-side extraction stays as-is. Regression risk is low (it only ever adds
   tokens to the bag) but `tests/test_coverage.py` snapshots will move — regen
   via `tests/regen_snapshots.py`. Verified against
   `output/abbott-associate-product-manager-2026-07-28/`: 8/25 → 12/25.
   </details>
3. **DONE — written (2026-09-25), not yet exercised on a live run.**
   `prompts/tailor_resume.md` §2 now implements the anchor-with-exceptions
   rule exactly as agreed below: default to the dominant profile's variant
   for every bullet; deviate only when a sibling variant states a JD-required
   fact the anchor variant lacks (explicitly NOT "reads better" / "uses the
   JD's word" / "raises coverage" — those are named as insufficient reasons
   in the prompt text itself); prefer `general` over a rival profile when
   deviating; cap ~1/3 of selected bullets; ban two adjacent non-anchor
   bullets in one role; record every swap in `omitted.md` under a new
   `cross-profile-swap` category (added to §7 alongside `never-selected`/
   `overflow-cut`) naming the anchor variant passed over and the fact that
   justified the swap. Summary (§4) deliberately left untouched — its own
   looser blending rule already matched the agreed design, and §2 now says so
   explicitly to avoid the two sections implicitly disagreeing again. Also
   fixed the actual contradiction that blocked this: old §2 said "decide per
   bullet independently" (unrestricted) while old line 66 only covered the
   no-variant-at-all fallback — neither one was the anchor-with-exceptions
   rule the A/B below argues for; both are now one coherent rule.
   **Not yet exercised live** — this is prompt text an LLM agent reads and
   (imperfectly) follows, so the only real test is watching it on an actual
   `resume-gen <jd>` run: did it anchor by default, invoke the exception only
   for a genuine JD-required fact, respect the cap/adjacency rule, and
   actually write the `cross-profile-swap` rows? Didn't spend a paid run
   purely to test a prompt tweak (matches how items 4/5 below were left for
   the next natural real use) — worth a deliberate glance at `omitted.md` on
   whatever real JD comes through next.
   <details>
   <summary>Original proposal + A/B investigation (2026-07-28), now implemented above</summary>

   `validate.py:194` accepts *any* variant of a bullet id, but
   `prompts/tailor_resume.md` (~line 66) only permits leaving the chosen
   profile when that profile has **no** variant. The Abbott re-fit showed
   re-picking a variant that already exists under another profile is a free,
   truthful coverage gain (3 swaps ≈ +4 terms). Proposed wording: allow picking
   any variant when it materially better matches the JD's own language, with
   the chosen profile still the default — and require `omitted.md` to record
   the swap (which variant, why), as the Abbott run now does.
   **Discussed with user 2026-07-28; sharpened, not yet written.** Note the
   prompt contradicts itself today: §2 line 58 says "decide per bullet
   independently", line 66 frames cross-profile as a *fallback only*. Fix both
   together. Agreed shape = **anchor with justified exceptions**: dominant
   profile is the default for every bullet; deviate only when the other variant
   carries a fact/metric the JD explicitly asks for (not synonym-level gains);
   prefer `general` over a rival angle (neutral register, no seam); cap ~1/3 of
   bullets and never two adjacent bullets in one role from different profiles
   (voice whiplash is most visible there); summary stays anchored (§4 already
   allows sentence-level blending there — that's the right place for it).
   Rationale the scorer can't see: variants carry *different metrics*, not just
   different wording (`master.example.yaml:88` — pm "4 engagement stages",
   bd "12 new relationships", dm "35% sign-up lift"), so a keyword-driven swap
   silently changes which achievement the reader sees, and can break §4a's
   "highlights should reinforce a selected bullet" rule. **Open decision:**
   user was offered an A/B (one JD, strict-single-profile vs cherry-picked,
   compare coverage + read both PDFs) to set the cap empirically — awaiting
   go-ahead before touching the prompt. **User said yes to the A/B (2026-07-28),
   on a real JD they need anyway so no tokens are spent on a throwaway.**
   Method agreed — costs *one* paid run: pay for the normal tailor run, then
   derive both arms from its `instance.yaml` by mechanically re-picking variants
   (arm A = force dominant profile, `general` only where absent; arm B = per
   bullet, whichever variant best matches the JD) and `resume-gen render` each
   (no-LLM subcommand, writes its own `coverage.md`). Selection is held
   constant so the variant dial is the only variable; both arms stay
   `validate`-clean since they only substitute real variants of the same id.
   Watch for arm B overflowing to 2 pages (longer variants) — that's a finding.
   Pick a **hybrid** posting; a single-angle JD makes both arms identical and
   the test says nothing. **A/B RUN 2026-07-28 — result in, and it argues
   AGAINST keyword-driven swapping.** JD: `output/abbott-product-manager-2026-07-28/`
   (Abbott Diabetes Care, consumer *digital* PM — website/CRO/GA4/SEO).
   Arm A = the paid run itself, which happened to be a clean strict control
   (`profile: dm`, dm variant on all 7 bullets that have one, `general` only for
   `boots_frontline` which has no dm). Arm B = greedy re-pick of every bullet's
   variant to maximize `coverage.py`'s score, selection/summary/highlights/skills
   held identical; built free via `resume-gen render` (script:
   `$CLAUDE_JOB_DIR/tmp/build_arm_b.py`), output `…-armB/`, validate clean, 1 page,
   2 lines free. **A 6/25 (24%) → B 8/25 (32%).** But both gained terms are
   junk: `conversion` comes from `boots_frontline`'s bd variant ("sales
   conversion" — retail pharmacy, not digital CRO), and `conversion rate` is a
   pure artifact — "conversion" from that Boots bullet + "rate" from
   `win_retention`'s bd variant ("90% repeat-order **rate**"), two unrelated
   bullets at two different companies. Meanwhile the `win_retention` dm→bd swap
   made the resume *substantively worse*: dm reads "customer retention …
   customer-facing content across product launches", bd reads "repeat-order rate
   across **hospital and clinic accounts**" — B2B institutional, the wrong
   direction for a JD about "consumer facing digital ecosystem" and "authentic
   consumer connections". So the scorer moved +8 pts while the resume got worse.
   **Conclusion: implement the anchor-with-exceptions rule as specified above,
   and make the exception test "the variant carries a fact the JD asks for",
   explicitly NOT "the swap raises coverage."** Caveat before over-generalizing:
   this JD is a poor match (15 of 25 terms are *content* gaps — GA4, Adobe
   Analytics, CMS, SEO/GEO, automation platforms), so the variant dial had little
   real work to do here; the earlier `abbott-associate-product-manager` re-fit
   did get a genuine +4 from 3 swaps. One JD, one data point.
   </details>
4. **DONE (2026-09-25) — `coverage.py` adjacency requirement.** New
   `bigram_pairs(text)` builds ordered, stemmed (word, next-word) pairs for
   true textual adjacency (shared `_is_adjacent_gap` helper with
   `extract_keyphrases`'s own bigram builder, so the two definitions of
   "adjacent" can't drift apart) plus the split halves of a compound token
   (keeps this in step with item 2's tokenizer fix — a JD bigram like
   "modern trade" still matches a resume's "modern-trade"). `Keyphrase.
   covered_by()` now takes an optional `bigrams` set: a unigram is covered
   by bag membership as before (order never mattered for one word); a
   bigram now requires `tuple(stems) in bigrams` — actually sitting next to
   each other somewhere, not just both words existing anywhere in the
   resume. `instance_text`/`master_text` split into segment-returning
   companions (`instance_segments`/`master_segments`) so bigram pairs are
   built **per bullet/summary/skill-item**, never across a join — otherwise
   the last word of one bullet and the first word of the next would
   register as "adjacent." `coverage_report()` builds both bags per side and
   passes them through. Old two-argument `covered_by(bag)` call sites still
   work (bigram checking falls back to the old bag-wide behavior only when
   no `bigrams` set is passed — `coverage_report` always passes one).
   Re-verified against the actual A/B bug (conversion/rate in two unrelated
   bullets): no longer scores as covered; a real adjacent phrase in one
   bullet still does (positive control). Re-ran the Abbott fixture:
   17/25 → 10/25 — a real drop, not a bug, since it's removing exactly the
   class of false positive this item targets (spot-checked several of the
   removed terms: zero segments even contained both words, let alone
   adjacently — pure whole-bag artifacts). 3 regression tests added.
   `pytest` 71/71; Docker image rebuilt.
5. **Web UI follow-ups (from the 2026-07-28 redesign)**: the new screen has not
   yet been driven through a *real* (paid) run — it was verified with a stub
   pipeline, so eyeball the step list and the rail on the next genuine
   generation. **2026-08-17: the same real-run check should specifically cover
   a `--fast`/Sonnet run that overflows**, to confirm the new page-count gate
   (see Log) actually fires — it's only been exercised with a synthetic 2-page
   `resume.aux` so far, not a live overflow-cap run. Two ideas deliberately
   left unbuilt, in priority order:
   (a) a live page-one preview that fills in while the agent writes (the
   highest-value idea from the design deck — needs a mid-run render or an
   `instance.yaml` parse); (b) an optional dark "developer view" showing the
   raw trace with per-step timings, useful when tuning prompts.
6. **Phase 8 leftover (optional)**: a demo GIF/asciinema of `./resume-gen jd.txt`
   for the README. The rest of Phase 8 is done (see What's done). Also possible:
   actually relocate the real bank to `~/.config/resume-gen/master.yaml` via
   `RESUME_GEN_MASTER` (indirection is wired; the move itself is untaken).
7. Two small open items from the original gaps list (`TODO.md` lines ~146,
   148): checked-in sample JDs for repeatable dry runs (mostly superseded by
   the Phase 5 fixtures — verify before treating as still open), and a
   versioning-compatibility check between `master.yaml`'s `schema_version`
   and the prompt/instance schema.

Full checklist with all sub-items and completion history: **`TODO.md`**.

## Log

- **2026-12-13** — Automated tailor run: `output/ubc-project-coordinator-2026-12-13/` — 1 page(s), 24% coverage, ~$2.79, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/university-of-alberta-research-coordinator-2026-12-13/` — 1 page(s), 12% coverage, ~$2.98, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/university-of-alberta-clinical-program-coordinator-2026-12-13/` — 1 page(s), 16% coverage, ~$2.52, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/_debug_mini/` — no metrics captured *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/cancer-care-alberta-clinical-trials-coordinator-2026-12-13-b/` — 2 page(s) — overflow cap hit, 28% coverage, ~$2.92, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/cancer-care-alberta-clinical-trials-coordinator-2026-12-13/` — exit 1, ~$0.88, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/covenant-health-consultant-2026-12-13/` — exit 1, ~$1.17, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/champion-petfoods-commercialization-pm-2026-12-13/` — 1 page(s), 17% coverage, ~$3.15, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/toronto-business-intelligence-consultant-2026-12-13/` — 1 page(s), 24% coverage, ~$4.47, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/nestle-assistant-marketing-manager-2026-12-13-b/` — 1 page(s), 24% coverage, ~$3.04, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- 2026-12-13: Added scripts/claim_slug.py (atomic unique output slug) and wired it into resume-gen step 2 after a same-company/same-title run went missing.

- **2026-12-13** — Automated tailor run: `output/nestle-assistant-marketing-manager-2026-12-13/` — 1 page(s), 23% coverage, ~$3.28, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/nestle-scientific-education-liaison-2026-12-13/` — 1 page(s), 24% coverage, ~$2.23, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/nestle-regulatory-affairs-2026-12-13/` — 1 page(s), 24% coverage, ~$1.99, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/abbott-market-access-manager-2026-12-13/` — 1 page(s), 31% coverage, ~$2.94, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/toronto-public-health-grants-coordinator-2026-12-13/` — 1 page(s), 16% coverage, ~$2.69, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/veeva-business-consultant-2026-12-13/` — 1 page(s), 19% coverage, ~$2.24, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- 2026-12-13: Added thailand location variant (Bangkok, Thailand) for Thai JDs; prompt §3a2 updated; rebuild Docker.

- 2026-12-13: Alberta-only "willing to relocate" header via meta.location_variants (prompt §3a3 + validator allowance + test); rebuild Docker.

- **2026-12-13** — Automated tailor run: `output/nutrien-project-coordinator-2026-12-13/` — 1 page(s), 36% coverage, ~$2.84, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/thermofisher-research-scientist-2026-12-13/` — 1 page(s), 35% coverage, ~$4.33, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/alignerr-oncology-clinical-researcher-2026-12-13/` — 1 page(s), 40% coverage, ~$3.25, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/ontariohealth-senioranalyst-2026-12-13/` — 1 page(s), 28% coverage, ~$4.01, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/cda-amc-pharmaceutical-reviews-officer-2026-12-13/` — 1 page(s), 8% coverage, ~$4.93, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/astrazeneca-clinical-study-administrator-2026-12-13/` — 1 page(s), 14% coverage, ~$2.40, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/uhn-clinical-research-analyst-2026-12-13/` — 1 page(s), 36% coverage, ~$3.05, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-13** — Automated tailor run: `output/hugel-account-manager-2026-12-13/` — 1 page(s), 32% coverage, ~$2.23, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- 2026-12-13: Header option A built (name+tagline left, contact right, accent headings; KPI banner retired in PDF/DOCX/prompt/coverage). Why: banner duplicated Summary and wasted space. Re-rendered 3 instances OK.
- 2026-12-13: Added prompts/tailor_resume.md §3a2: Thailand-based JDs -> Thailand roles only (no thaifest/yorkta/restaurant/Toronto relocation line). Prompt-only, untested on a fresh run; the existing Thailand resume already complies. Header location still needs the th bank (or a meta override, see What's next).
- 2026-12-13: Phone -> Thai mobile number in master.yaml (backup synced). Built Thailand-market general resume off a derived th master (Pathum Thani base) and hand-deduped summary/banner/education/certs. Template untouched. Follow-up idea: a deterministic duplicate-content lint in validate/coverage, and a first-class `--market th`/meta override instead of a derived bank.
- **2026-12-13** — Automated tailor run: `output/general-bd-pm-thailand-2026-12-13/` — 1 page(s), 48% coverage, ~$4.00, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-08** — Automated tailor run: `output/hello-health-bd-manager-2026-12-08/` — 1 page(s), 31% coverage, ~$2.61, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-08** — Automated tailor run: `output/fmcg-brandmanager-2026-12-08/` — 1 page(s), 48% coverage, ~$2.96, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- 2026-12-07: Added opt-in `--pages=2` (RESUME_GEN_MAX_PAGES=2; default stays 1; page 2 kept only if 12+ lines; image rebuilt). master.yaml: 7 truthful skill items added (partnerships, opportunity assessment, project coordination, vendor selection, clinical research/CRO, HCP education, regulatory & quality standards), each backed by an existing bullet.
- **2026-12-07** — Automated tailor run: `output/cancer-care-alberta-clinical-trials-coordinator-2026-12-07/` — 1 page(s), 16% coverage, ~$2.27, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-07** — Automated tailor run: `output/alimentiv-clinical-project-manager-2026-12-07/` — 1 page(s), 20% coverage, ~$3.05, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-07** — Automated tailor run: `output/sterimax-business-development-associate-2026-12-07/` — 1 page(s), 16% coverage, ~$2.59, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-06** — Automated tailor run: `output/google-digitalstrategylead-2026-12-06/` — 1 page(s), 24% coverage, ~$2.96, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-06** — Automated tailor run: `output/cencora-patient-support-2026-12-06/` — 1 page(s), 0% coverage, ~$2.92, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-05** — Automated tailor run: `output/sp-global-operations-analyst-2026-12-05/` — 1 page(s), 4% coverage, ~$2.98, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-12-02** — Automated tailor run: `output/bayshore-client-service-manager-2026-12-02/` — 1 page(s), 15% coverage, ~$3.83, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- 2026-11-22: master.yaml `lgchem` company renamed "LG Chem Life Science (Thailand) Ltd." → "LG Chem Life Science Ltd." (user does not want location labelled); backup synced. Only affects future renders.
- 2026-11-20: Added locations toggle (default off) — CLI flag, env var, web checkbox; 95 tests pass; image rebuild pending.
- 2026-11-18: Portfolio URL is now chantamas.com (was jjoopjip.github.io): edited `master.yaml` line 63 (backup auto-syncs) and re-rendered resume + cover letter for genericbd-bdspecialist-2026-11-10. Other older output/ folders still show the old URL.
- **2026-11-17** — Automated tailor run: `output/origins-online-commerce-planning-manager-2026-11-17/` — exit 1, 44% coverage, ~$1.92, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/clinchoice-project-manager-2026-11-17/` — 1 page(s), 32% coverage, ~$3.37, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/oceanmd-product-launch-specialist-2026-11-17/` — 1 page(s), 36% coverage, ~$4.06, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/freyr-regulatory-pm-2026-11-17/` — 1 page(s), 30% coverage, ~$3.03, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/gsk-patient-support-programs-2026-11-17/` — 1 page(s), 47% coverage, ~$3.89, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/cpg-pm-innovation-commercialization-2026-11-17/` — 1 page(s), 36% coverage, ~$2.77, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated cover-letter run: `output/bbraun-project-manager-2026-11-17/` — 1 page(s), 16% coverage, ~$0.64, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/bbraun-pm1-2026-11-17/` — no metrics captured *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/alexion-patientexperienceassociate-2026-11-17/` — 1 page(s), 42% coverage, ~$3.01, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated tailor run: `output/sentrex-program-manager-2026-11-17/` — 1 page(s), 48% coverage, ~$3.94, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-17** — Automated cover-letter run: `output/indero-project-manager-vendor-management-2026-11-17/` — 1 page(s), 40% coverage, ~$0.67, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- 2026-11-17: Web UI default tier is now `fast` (Sonnet/medium) in app.py + index.html; "Best quality (slow)" (Opus/high) is an opt-in toggle. Saves time/tokens.
- **2026-11-11** — genericbd-bdspecialist: turned `cover_note.txt` into a 1-page letter (hand-written `cover_letter.yaml`, same facts, no LLM) and rendered cover_letter.pdf/.docx locally via `scripts/generate_resume.py cover` (Docker was down; tectonic is local). Drafts page picks them up automatically.
- **2026-11-11** — Drafts page now lists a run's cover letter (cover_letter.pdf/.docx were already in ARTIFACTS) and also hand-written `cover_note.txt` (added to `ARTIFACTS`/`DOWNLOADABLE` in web/app.py + labels in index.html). Web service restarted; tests pass.
- **2026-11-11** — User couldn't see the cover letter for genericbd-bdspecialist-2026-11-10: it's only a plain `cover_note.txt` (hand-written, no cover_letter.yaml/PDF), which the web UI doesn't surface. Sent the file to the user directly; no code changes.
- **2026-11-11** — PR-friend BD resume: per user, removed Veeva CRM from this run's Tools line and restored "AI tools (ChatGPT, Claude Code)"; Tools now Salesforce, IQVIA, Power BI, PowerPoint, Excel, AI tools. Veeva CRM left in master.yaml (instance-only change). Re-rendered 1 page, validator ✓; Artifact synced.
- **2026-11-10** — PR-friend BD resume skills pass: user confirmed she has used Salesforce, Veeva CRM, IQVIA, Power BI, PowerPoint (added to master.yaml `tools_analytics`; additive edit only). Added "Feasibility & P&L analysis" and "Licensing (in-licensing / out-licensing)" to master `strategy_ops` and used them in the run's instance instead of "Hypothesis-driven analysis"; dropped "Claude Code/ChatGPT" from this resume's Tools. User holds no other certs and needs none (postings weigh experience; PMP suffices). Re-rendered, 1 page, validator ✓; Artifact page skills updated.
- **2026-11-10** — Hand-edited `output/genericbd-bdspecialist-2026-11-10/instance.yaml` (PR-friend BD resume): added thaifest (partnerships + outreach bullets) under Volunteer, dropped Boots role and two thin skills lines to fit 1 page; re-rendered, validator ✓. master.yaml untouched. Also fixed renderer bug: en dash (–) in bullet text was dropped from the PDF ("ThailandCanada") because `scripts/render_pdf.py` `_TEX_SPECIAL_CHARS` only mapped em dash; added `\textendash{}`, image rebuilt, 95 tests pass. Wrote `cover_note.txt` in the same output folder (PGWP "valid until 2029" mentioned there only; generic greeting, no names). Published one private Artifact page combining cover note + resume (HTML copy of the PDF content; PDF/DOCX in the output folder remain the files to attach).
- **2026-11-10** — Automated tailor run: `output/genericbd-bdspecialist-2026-11-10/` — 1 page(s), 40% coverage, ~$2.70, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-10** — Research only (no code): user wants ONE resume for a friend to circulate, aimed at Ontario PR (= permanent residence, NOT public relations) fit. Findings: OINP replaced all 8 streams (incl. Masters Graduate) with Ontario Workforce Priority (OWP) on 2026-06-25; needs full-time permanent Ontario job offer, TEER 0-3 = degree + CLB 6 + (6 mo with employer or 2 yrs in NOC in last 5). Express Entry healthcare category may cover pharmacists (unverified). User decisions so far: lane = BD/marketing pharma & medtech (bd profile); has valid PGWP but it goes in the cover note ONLY, not on the resume; drop ALL restaurant roles; include thaifest under Volunteer with partnerships bullets first. Resume not yet generated (no JD exists, so needs a synthetic generic BD posting or `general`/`bd` profile run via --fast/Sonnet).
- **2026-11-09** — Automated tailor run: `output/fortrea-project-safety-lead-2026-11-09/` — 1 page(s), 37% coverage, ~$2.30, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-05** — Automated tailor run: `output/alimentiv-project-support-2026-11-05/` — 1 page(s), 15% coverage, ~$2.94, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-11-05** — Added screenshot-of-JD input (`scripts/jd_from_image.py`, web `/jd-from-image` + "Add screenshot" button, `resume-gen <images>`), because LinkedIn blocks copying postings. First real-world check still needed: a phone screenshot of an actual LinkedIn posting.
- **2026-10-29** — Automated tailor run: `output/oncoustics-clinical-ops-coop-2026-10-29/` — 1 page(s), 28% coverage, ~$1.88, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-29** — Automated tailor run: `output/opulence-regulatory-affairs-2026-10-29/` — 1 page(s), 48% coverage, ~$2.27, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-29** — Automated tailor run: `output/grifols-quality-systems-associate-2026-10-29/` — 1 page(s), 20% coverage, ~$2.15, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-29** — Automated tailor run: `output/clinicalresearch-crc-2026-10-29/` — no metrics captured *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-29** — Fixed exit 127 caused by my own fill-the-page edit: unescaped double quotes inside resume-gen's double-quoted TASK string made `the page` run as a shell command. Lesson: no bare `"` inside that TASK heredoc-style string.
- **2026-10-29** — Fill-the-page rule (user: all resumes should look fullest): prompts/tailor_resume.md §6 + resume-gen step 5 now tell the agent to keep adding verbatim master content (relevant bullets → relevant role → supporting content) while `fit.lines_free` >= 2. Prompt-only; not yet validated on a live run — check next run's `lines_free` is 0-1. Existing 3 resumes not regenerated.
- **2026-10-29** — Investigation (no code change): last 3 resumes (muji x2, confidential-bsm 10-22) are NOT under-packed from font size — all render at the 10.0pt/0.3in/0.4in floor; free space is only 10/39/23pt (0/3/1 lines). Spare lines exist only because the agent's relevance gating left bullets out; remedy would be the agent backfilling `lines_free`, not shrinking type (already at schema minimum).
- **2026-10-29** — Automated tailor run: `output/muji-assistant-store-manager-2026-10-29/` — 1 page(s), 12% coverage, ~$2.69, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-23** — Web UI: moved the pinned "General résumés" card from the Generate tab into the top of the Drafts tab (`web/templates/index.html`; template is read from disk by the service, no Docker rebuild needed).
- **2026-10-16** — Automated tailor run: `output/general-restaurant-manager-2026-10-16/` — 1 page(s), 25% coverage, ~$2.54, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-15** — Automated tailor run: `output/general-receptionist-2026-10-15/` — 1 page(s), 27% coverage, ~$2.10, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/google-account-manager-2026-10-13/` — 1 page(s), 28% coverage, ~$2.58, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/confidential-marketingmanager-2026-10-13/` — 1 page(s), 36% coverage, ~$3.26, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/chanel-fashion-advisor-2026-10-13/` — 1 page(s), 5% coverage, ~$3.55, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/general-pharmacy-assistant-2026-10-13/` — 1 page(s), 64% coverage, ~$2.33, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/moet-hennessy-sales-manager-2026-10-13/` — 1 page(s), 32% coverage, ~$2.19, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/general-project-manager-2026-10-13/` — 1 page(s), 45% coverage, ~$2.40, sonnet *(corrected by hand: the launcher had attributed this run to beauty-brandmanager, slug-detection bug fixed same day)*
- **2026-10-13** — Automated tailor run: `output/general-business-development-manager-2026-10-13/` — 1 page(s), 36% coverage, ~$2.59, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/confidential-product-marketing-manager-2026-10-13/` — 1 page(s), 50% coverage, ~$3.27, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/aestema-bd-2026-10-13-b/` — 1 page(s), 51% coverage, ~$3.85, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/aestema-bd-2026-10-13/` — exit 1, ~$0.83, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/zuelligpharma-strategicpartnerships-2026-10-13/` — 1 page(s), 36% coverage, ~$2.48, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/advanced-research-group-business-development-manager-2026-10-13/` — 1 page(s), 44% coverage, ~$2.15, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/exeltis-mkam-2026-10-13/` — 1 page(s), 36% coverage, ~$3.00, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/dksh-sales-marketing-manager-2026-10-13/` — 1 page(s), 28% coverage, ~$3.52, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/dksh-client-management-2026-10-13/` — 1 page(s), 40% coverage, ~$2.06, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/yikon-genomics-bd-manager-2026-10-13/` — 1 page(s), 20% coverage, ~$2.44, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/nestle-bd-executive-2026-10-13/` — 1 page(s), 28% coverage, ~$2.52, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/molecular-diagnostics-bd-2026-10-13/` — 1 page(s), 21% coverage, ~$2.34, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/lazada-strategic-partnership-2026-10-13/` — 1 page(s), 18% coverage, ~$2.17, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/tc-pharma-ibm-2026-10-13/` — 1 page(s), 36% coverage, ~$1.87, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/dchauriga-bd-manager-2026-10-13/` — 1 page(s), 44% coverage, ~$2.09, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/harrison-assessments-senior-manager-product-bd-2026-10-13/` — 1 page(s), 28% coverage, ~$1.99, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/prtr-oem-sourcing-manager-2026-10-13/` — 1 page(s), 20% coverage, ~$2.85, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/yoyou-sales-manager-2026-10-13/` — 1 page(s), 20% coverage, ~$2.44, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/medpace-clinical-research-associate-2026-10-13/` — 1 page(s), 24% coverage, ~$2.51, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-17** — User details: Khao San Road team ~6, 40h/wk summer + 24h school term, no lead duty -> new bullet `server_team` (replaces `server_ops` on the restaurant resume for space); holds Smart Serve (added cert `smartserve`, prompt: always on hospitality JDs, else only if a line is spare, first cert dropped); does NOT hold Food Handler (don't add until she does). Restaurant resume re-rendered by hand, 1 page.
- **2026-10-16** — Restaurant/FOH manager resume: researched Job Bank NOC 60030 + Toronto postings; user supplied 3 more restaurant jobs (Teow Tem Toh full-time since Aug 2026 incl. inventory purchasing + complaints; Kao Kang Sep-Nov 2025; Chapayom Mar-Apr 2025, all Toronto) -> added to master.yaml under new `hospitality` section (server moved there, keeps `additional: true`; backup copy master.before-hospitality.yaml in scratchpad). Prompt §4b rewritten: restaurant JDs keep all 4 roles + section first; other JDs drop the 3 new roles. Tailor still cut `server` on overflow (before the §6 patch), so I hand-restored it: `output/general-restaurant-manager-2026-10-16/` (1 page, 41%; original tailor output kept as instance.tailor-original.yaml). Kao Kang/Chapayom have only one generic bullet each (user gave no detail) -> ask for more if wanted. Card added to phone page.
- **2026-10-15** — General receptionist resume: researched Job Bank NOC 14101 + Toronto clinic/office postings, wrote composite JD, Sonnet run -> `output/general-receptionist-2026-10-15/` (1 page, 27% coverage; weak by nature, senior bank vs entry role). Hand-added 'Excel & Google Sheets (advanced)' to Tools (tailor dropped it; JDs ask for MS Office). Added a Receptionist card to the phone page.
- **2026-10-13** — Phone access to general resumes: web UI has a pinned 'General résumés' card (PM / BD / Pharmacy Assistant → newest output/general-*-<date> run, `GET /general`) with a big 'Open PDF' button (`/download?...&view=1` serves inline). Reachable at the Tailscale URL already in README.
- **2026-10-13** — Diagnosed 'what's wrong': (1) 2 web runs (aestema, an unnamed product-marketing JD) died at 17:16 on the Claude session usage limit; (2) a client disconnect hung runs forever (fixed, b764a06, +2 tests, service restarted, 3 stuck processes cleared). Re-ran both + fresh general BD/PM/pharmacy-assistant resumes on the refined bank, all Sonnet (user: Sonnet only). Fixed a 3rd bug: run_and_capture took the first output/<slug>/ mention as the run's folder, so a re-run of a JD saved in output/<old>/ logged cost to the wrong run; now prefers the `mkdir output/<slug>` folder (+3 tests).
- **2026-10-13** — Pushed refinement commits 720f0f6..e1fe02a to origin/main (checked: no master.yaml, REFINEMENT_QUESTIONS.md or output/ in them).
- **2026-10-13** — Refinement Step 9: paid Lilly run checked against the critique list. All pass (5+ yrs, sections, reverse-chron, no Thai Festival/dairy/German, PSP present, relocation in summary + letter, 1 page) except an unbacked 'budget' summary claim, which was hand-removed and re-rendered for free. Dropped '(dotted-line)' from ot_rd_lead per the user.
- **2026-10-13** — Automated tailor run: `output/lilly-psp-associate-2026-10-13/` — 1 page(s), 40% coverage, ~$6.38, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Automated tailor run: `output/pasona-bd-manager-2026-10-13/` — 1 page(s), 24% coverage, ~$2.48, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-13** — Steps 4-5 of resume refinement: 5 overclaims fixed, 7 bullets added, coursework + letter_facts mechanisms; free Lilly preview 52% (was 48%), 1 page. Paid Lilly run awaits user OK.
- **2026-10-13** — Collected all 16 refinement answers interactively (in `REFINEMENT_QUESTIONS.md`). Found 5 bank overclaims to fix: Otsuka budget/on-time, LG Chem NLEM 'secured', Winnergy 90% 'hospital' accounts, Winnergy budget 'owned'. No bank edits yet.
- **2026-10-13** — Resume refinement (user critique of Lilly PSP output): honest experience length + relocation line in summaries, de-dashed bullets, experience sections + reverse-chron renderer, publications/language subsets, cover-letter rules. Steps 4/5/9 wait on `REFINEMENT_QUESTIONS.md`. 83 tests green; Docker image rebuilt; master backup synced.
- **2026-10-13** — Session end: merged `web-ui-refresh` -> `main` and pushed; handoff updated (general BD/PM resumes done, Safari-disconnect fix queued as top What's-next item, README caveat added).
- **2026-10-09** — Automated tailor run: `output/general-project-manager-2026-10-09/` — 1 page(s), 58% coverage, ~$3.79, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-09** — Automated tailor run: `output/general-business-development-manager-2026-10-09/` — 1 page(s), 40% coverage, ~$3.17, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-08** — Automated tailor run: `output/general-business-development-project-manager-2026-10-08/` — 1 page(s), 51% coverage, ~$4.28, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-08** — Investigated: web run dies when Safari backgrounds/screen locks. Cause: `web/app.py` `_run_pipeline` ties the `resume-gen` subprocess to the streaming HTTP response; client drop -> BrokenPipeError in `emit` -> subprocess orphaned with closed stdout pipe (dies on next write), no result/tracker push. No code changed. Fix proposed: run job in background thread, buffer log, let page poll/reconnect by run id.
- **2026-10-07** — Automated tailor run: `output/general-pharmacy-assistant-2026-10-07-b/` — 1 page(s), 64% coverage, ~$2.06, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-07** — Automated tailor run: `output/general-pharmacy-assistant-2026-10-07/` — 1 page(s), 13% coverage, ~$1.80, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-07** — Automated cover-letter run: `output/tmu-operations-project-specialist-2026-10-07/` — 1 page(s), 18% coverage, ~$0.79, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-10-06** — Phone access set up via Tailscale Serve (tailnet-only HTTPS):
  generator at `https://joopjips.taile8e7eb.ts.net`, tracker on `:8443`. Serve
  config persists in tailscaled; no app/code changes (still bound to
  127.0.0.1). Documented in README "Using it from your phone".

- **2026-09-29** — Policy change: `thaifest` role un-pinned, now
  relevance-gated like any other role (`prompts/tailor_resume.md` §3b/§6);
  dropped it from the Cencora instance and used the freed space to restore
  `lg_xfn_kpi` and `win_retention` (customer-success angle); now 1 page, 1
  line free, coverage 21%→25%.
- **2026-09-29** — Manual fix on Cencora overflow-cap run: dropped highlights
  line, moved PMP into education (full name, `master.yaml` edited + synced),
  recategorized skills for JD fit; re-rendered to 1 page, 0 lines free, no
  LLM cost.
- **2026-09-29** — Automated tailor run: `output/cencora-program-manager-2026-09-29/` — 2 page(s) — overflow cap hit, 21% coverage, ~$2.27, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Manual swap-B on `bbraun-project-manager-2026-09-28-b`:
  Otsuka `ot_launch` → `ot_iv_licensing`, `resume-gen render` (no LLM cost)
  → 16%→20% (5/25), `infusion therapy` now covered, 1 page, 0 lines free.
- **2026-09-28** — Automated tailor run: `output/bbraun-project-manager-2026-09-28-b/` — 1 page(s), 16% coverage, ~$2.32, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Added Thai Otsuka IV-solutions/parenteral-nutrition
  content (new bullet `ot_iv_licensing`) and reworded `ot_launch`/
  `ot_clinical` to say "enteral-nutrition medical-food products", to raise
  B. Braun Project Manager coverage. Web-search-confirmed Thai Otsuka is a
  real B. Braun competitor first; scope confirmed with user before writing.
- **2026-09-28** — Automated tailor run: `output/bbraun-project-manager-2026-09-28/` — 1 page(s), 16% coverage, ~$2.37, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Automated tailor run: `output/riverside-natural-foods-associate-plm-2026-09-28/` — 1 page(s), 36% coverage, ~$2.63, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Automated tailor run: `output/red-nucleus-digital-project-manager-2026-09-28/` — 1 page(s), 32% coverage, ~$2.62, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Automated tailor run: `output/bioenterprise-program-manager-2026-09-28/` — 1 page(s), 49% coverage, ~$2.52, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Extended the cover letter's no-em-dash rule to
  `prompts/tailor_resume.md` (§1 Absolute Rule 5 + §8 self-check), scoped to
  the Summary field since that's the only resume content the LLM rewrites.
  User request: "no em dash in resume too."
- **2026-09-28** — Manual swap-B on the Lilly PSP Associate `-d` instance
  (no LLM cost): dropped `win_process_design`, added `ot_regulatory` back
  → `output/lilly-psp-associate-2026-09-28-e/`, 48% (12/25), 1 page, 2 lines
  free, validate-clean. Brought back `patient safety` per user's explicit
  ask, in place of chasing `brands`.
- **2026-09-28** — Automated tailor run: `output/lilly-psp-associate-2026-09-28-d/` — 1 page(s), 44% coverage, ~$4.72, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Automated tailor run: `output/lilly-psp-associate-2026-09-28-c/` — 1 page(s), 44% coverage, ~$3.73, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Added real `master.yaml` content: `lg_nlem`/`ot_nlem`
  bullets (Thailand healthcare-scheme fit assessment + National List of
  Essential Medicines listing, confirmed-successful outcome, same at LG
  Chem and Thai Otsuka — user-volunteered, confirmed via clarifying
  questions before writing). Closes `government affairs` as a content gap
  on the Lilly PSP posting (now selection gap, not yet exercised on a live
  tailor run). `pytest` 71/71 green; synced to backup.
- **2026-09-28** — Raised Lilly PSP Associate coverage 19%→44%: truthful
  `master.yaml` rewording of 5 bullets (`lg_patient_access`, `ot_regulatory`,
  `ot_access`, `lg_intelligence`, `win_retention`) to name already-true facts
  in the JD's vocabulary (market access, patient support, patient safety,
  customer experience, brands), plus a real `coverage.py` bug fix — the
  scorer never read Education/Certifications, so "project management" showed
  as a content gap despite being on the resume twice. Docker rebuilt, full
  `pytest` 71/71 green. See What's done.
- **2026-09-28** — Automated tailor run: `output/lilly-psp-associate-2026-09-28-b/` — 1 page(s), 40% coverage, ~$4.06, opus *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Added a no-em-dash/no-dash-punctuation rule to
  `prompts/tailor_cover_letter.md` (user request — cover letters were
  reading as AI-written because of the dash habit). Compound words and date
  ranges still fine. Prompt-only, no rebuild needed. Verified against the
  UHN cover letter: found and rewrote 6 pre-existing em dashes, re-rendered
  clean (1 page, valid, no facts changed).
- **2026-09-28** — Wrote and rendered `cover_letter.yaml`/`.pdf`/`.docx` for
  the UHN run (`output/uhn-project-manager-2026-09-25/`), grounded only in
  that instance's already-selected bullets (ot_launch full-lifecycle
  delivery, ot_access communication-strategies/stakeholder-alignment,
  boots_frontline pharmacist background, lg_stakeholders cross-functional
  engagement) — no facts outside `instance.yaml`. Written directly per
  `prompts/tailor_cover_letter.md` rather than via the headless
  `resume-gen cover-letter` path (already had full context loaded; avoids
  paying for a second LLM session). 1 page, valid on render.
- **2026-09-28** — Corrected Chulalongkorn University degree in `master.yaml`
  (locked field): "Bachelor of Pharmacy" → "Doctor of Pharmacy", per user
  ("my graduation letter stated it as Doctor of Pharmacy"). Also fixed in
  the live `output/uhn-project-manager-2026-09-25/instance.yaml` (locked
  fields must match master verbatim) and re-rendered — still 1 page, 53%
  coverage, valid. Dozens of OLDER `output/*/instance.yaml` runs still say
  "Bachelor of Pharmacy" — left as-is (historical generated artifacts, not
  source of truth); only fix those if the user says one was actually sent
  out under the wrong degree name.
- **2026-09-28** — Automated tailor run: `output/lilly-psp-associate-2026-09-28/` — 1 page(s), 19% coverage, ~$0.85, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Built `coverage.py` employer-self-reference exclusion
  (`_org_self_reference()`, structured-field signal only). Caught and fixed
  two live false positives before landing: `Reports to:` absorbed as an org
  field wiped every project/manager keyphrase (score regressed 53%→30%);
  multi-word field values absorbed word-by-word as unigrams struck ordinary
  domain vocabulary ("care") along with the org name. A tried prose-based
  acronym signal was dropped entirely — false-positived on this repo's own
  real-estate PM fixture (CREM/"real estate" ambiguity, then swept up
  legitimate DCF/NPV finance acronyms). UHN run back to 53% via general
  infra instead of one-off edits. `pytest` 71/71, Docker rebuilt. See What's
  done for full writeup.
- **2026-09-28** — Automated tailor run: `output/get-well-family-health-team-project-manager-2026-09-28/` — 1 page(s), 40% coverage, ~$0.78, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-28** — Raised UHN run coverage 37% → 53% (14/25): `coverage.py`
  `interest-holder`→`stakeholder` synonym fold + `skill`/`recruitment`
  boilerplate additions (scorer-accuracy fixes), `master.yaml` `ot_launch`/
  `ot_access` pm-variant rewording (truthful — user confirmed end-to-end
  project delivery), swapped `win_process_design` out of the UHN instance to
  hold 1 page. Docker rebuilt, `pytest` 71/71 green. See What's done.
- **2026-09-25** — Automated tailor run: `output/uhn-project-manager-2026-09-25/` — 1 page(s), 37% coverage, ~$2.76, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-25** — Automated tailor run: `output/patsnap-project-manager-2026-09-25/` — 1 page(s), 33% coverage, ~$2.59, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-25** — Automated tailor run: `output/wesco-project-manager-2026-09-25/` — 1 page(s), 18% coverage, ~$1.66, sonnet *(logged automatically by scripts/append_handoff_log.py)*
- **2026-09-25** — Fixed the `coverage.py` bigram-adjacency bug (What's next
  item 4, found during the 2026-07-28 A/B): a multi-word JD phrase used to
  score as "covered" if both its words appeared ANYWHERE in the resume, even
  in two unrelated bullets ("conversion" + "rate" from different roles
  counted as "conversion rate"). New `bigram_pairs()` + segment-aware
  `instance_segments()`/`master_segments()` require true adjacency instead
  — composes correctly with item 2's compound-token fix (a JD bigram still
  matches a resume's hyphenated form of the same term). Re-verified against
  the real A/B bug scenario and the Abbott fixture (17/25 → 10/25, all
  removed terms confirmed as genuine false positives); 3 regression tests;
  `pytest` 71/71; Docker image rebuilt.
- **2026-09-25** — Wrote the cross-profile variant lever into
  `prompts/tailor_resume.md` §2 (What's next item 3): anchor to the dominant
  profile by default, deviate per bullet only when a sibling variant states a
  JD-required fact the anchor lacks (never for "reads better" / coverage-
  chasing — the 2026-07-28 A/B showed that makes the resume worse while the
  score goes up), prefer `general` over a rival profile, cap ~1/3 of bullets,
  ban adjacent non-anchor bullets in one role, record every swap in
  `omitted.md` under a new `cross-profile-swap` category (§7). Also fixed the
  prompt's internal contradiction (old §2 said "decide per bullet
  independently" while old line 66 only covered the no-variant fallback).
  Summary (§4) deliberately left alone — already matched the agreed design.
  Prompt-only change, no code touched; `pytest` 68/68 (unaffected, as
  expected). Not yet exercised on a live run.
- **2026-09-25** — Verified the duplicate-JD warning click-through (0a)
  against the live `resume-generator.service`: 409 JSON path and
  `force=1` retry both confirmed with real requests (the `force=1` run was
  deliberately killed within ~2s of confirming it launched, to avoid real
  API spend on a smoke test — no artifacts left behind, semaphore slot
  confirmed released). Found one minor UX gap: "View it in Drafts" doesn't
  visually highlight the matched entry, just reloads the list. Couldn't get
  an actual rendered-browser screenshot — this sandbox lacks headless-
  Chromium's system deps and has no usable `sudo` to install them.
- **2026-09-25** — Fixed the `coverage.py` compound-token tokenizer bug
  (What's next item 2): `tokens()` now emits a hyphen/slash-joined compound
  both whole and split ("modern-trade" → modern-trade, modern, trade),
  additive only, plus a small closed-compound lookup for "healthcare" →
  health+care. `extract_keyphrases` untouched, so keyphrase snapshots didn't
  move. Re-verified on the Abbott fixture (14/25 → 17/25, all 3 new matches
  genuine); 3 regression tests added; `pytest` 68/68; Docker image rebuilt.
- **2026-09-25** — Deleted the two test rows the concurrency live-test had
  auto-created in the application tracker (app_id 19, 20) — user explicitly
  asked for it, clearing the earlier permission-classifier block.
- **2026-09-24** — Concurrent-run + handoff-race hardening (see What's done /
  What's next 00): fired real overlapping `/generate` requests and a real
  `resume-gen --fast` run against three throwaway synthetic JDs (Quillmark,
  Marrow & Finch, Zylotech — fictitious companies invented purely to test
  attribution/locking) to prove out the concurrency and handoff-logging fixes
  live. Their `output/*/` folders and their auto-created rows in the
  application tracker are test artifacts, not real applications — the
  `output/` folders have been removed; the tracker rows still need manual
  cleanup (curl-based deletion was correctly blocked by the permission
  classifier as an irreversible action — see What's next). Their automated
  Log lines are omitted here for that reason (this note replaces them).
- **2026-09-24** — Tailored-run (product use, no code change): generated a
  `pm`-profile draft for a Pharma Medica Research (PMRI) CRO Project Manager JD
  → `output/pharmamedica-projectmanager-2026-09-24/`. Overflow on first render
  (~12 lines over); one §6 trim (dropped `server` + 4 lowest-priority bullets)
  reached 1 page; one same-role coverage swap (`ot_regulatory`→`ot_access`)
  landed the JD-central term "progress" (coverage 26%→30%). 3 renders total.
- **2026-09-24** — Enabled concurrent web-UI generations: replaced the two
  shared-state races (`output/` before/after diffing in `web/app.py`, "newest
  transcript by mtime" in `scripts/session_cost.py`) with per-run detection —
  new `scripts/run_and_capture.py` reads a run's own `sessionId` + chosen
  `output/<slug>/` off its own stdout stream; `resume-gen` and `web/app.py`
  both consume it instead of guessing off shared directory state.
  `_run_lock` is now `threading.Semaphore(RESUME_WEB_CONCURRENCY=2)`. 65/65
  tests green. See What's done / What's next (00) for the still-open
  real-browser smoke test.
- **2026-09-24** — **Tailored run: Marks (Propelis Group), Project Manager**
  (creative/consumer-experience agency PM; project plans/schedules/budgets,
  margins/VCM, gates/risk/commercial controls, PMO governance, Workfront,
  central point of contact for designers/strategists/copywriters, client
  relationship mgmt, process improvement). Output
  `output/marks-project-manager-2026-09-24/` → **1 page (exit 0)**, ~1 line free.
  Profile **pm** (renderer agreed: pm 61, top of four). Lean first pass (12
  bullets / 6 roles incl. `server`) overflowed 2 pp / ~10 lines; §6 edit 1
  dropped `server` role + `win_process_design` (longest) + `lg_stakeholders`
  → still 2 pp / ~3 over; §6 edit 2 trimmed `thaifest` to its single strongest
  bullet (`tf_partnerships`) → 1 page. Final: thaifest(tf_partnerships),
  winnergy(win_b2c/win_portfolio/win_team), lgchem(lg_xfn_kpi),
  otsuka(ot_launch/ot_access), boots(boots_frontline); highlights
  hl_experience/hl_gpa/hl_skus. Coverage 32% (8/25). No coverage swap taken —
  selection_gap terms were generic ("process") or not literal in any omittable
  bullet ("clients"/"timelines"/"plans"); only ~1 line free. `omitted.md` written.
  Draft only, not submitted. `master.yaml` untouched.
- **2026-09-24** — **Tailored run: Publicis Health Toronto, Project Manager**
  (agency PM, pharma advertising DTC/HCP; scope/schedule/budget, timelines, risk,
  resource mgmt, cross-functional creative/MedReg/dev/QA, digital + traditional
  ad projects, MS Project/JIRA). Output
  `output/publicis-project-manager-2026-09-24/` → **1 page (exit 0)**. Profile
  **pm** (renderer agreed: pm 64, top of four). Lean first pass (11 bullets / 6
  roles incl. `server`) overflowed 2 pp / ~12 lines; one §6 edit dropped the
  `server` additional role + the lowest-priority bullet from thaifest/winnergy/
  lgchem (`tf_partnerships`/`win_portfolio`/`lg_feasibility`) + `hl_skus` (its
  20+ SKUs metric lived only in the cut `win_portfolio`) → 1 page, 0 lines free.
  Then §4 summary keyword nudge: reworded connective prose "digital and
  traditional campaigns" → "…advertising" (she did billboard/TV advertising —
  real, not invented) → **coverage 36%→48%** (9→12/25); "advertising",
  "advertising projects", "pharma advertising" all moved gap→covered, still 1
  page. Residual `selection_gap` (lead project / project plans / resources /
  experience) is generic tokenized fragments, not chased on a 0-slack page.
  Final: 7 bullets / 5 roles — thaifest(tf_infrastructure),
  winnergy(win_gtm_channels, win_b2c), lgchem(lg_xfn_kpi), otsuka(ot_launch,
  ot_regulatory), boots(boots_frontline); highlights hl_experience + hl_gpa.
  `omitted.md` written. Draft only, not submitted. No code/prompt/master changes.

- **2026-09-24** — **Tailored run: Info-Tech Research Group new-business sales
  (hunter, London ON hybrid)** → `output/infotech-business-development-2026-09-24/`.
  Pure net-new B2B sales JD (prospect/close, engage CIOs & senior IT leaders) →
  `bd` profile (renderer suggested `pm` on pharma-vocab weight; bd is the right
  human call for a sales resume). Lean first pass (13 bullets/6 roles) overflowed
  2pp/~10 lines; per §6 dropped `server` role + `tf_outreach`/`win_ceo`/
  `lg_stakeholders`/`ot_clinical` in one edit → 1 page, 3 lines free. Added the
  strongest omitted bullet `win_ceo` (CEO/executive engagement, core to the JD)
  back into the free space → 1 page (exit 0), 2 lines free, 9 bullets/5 roles.
  `selection_gap` left as generic singles (build/client/growth — not literally in
  any omitted bd bullet); coverage 26%, rest is content-gap (territory/prospect-
  list terms the bank can't cover). Draft only.

- **2026-09-24** — **Tailored run: McLean & Company Inside Account Executive (remote Canada).**
  Pure new-business/B2B prospecting sales JD → `bd` profile (renderer suggested `pm`
  but on a near-tie of generic sales terms; bd is the right human call). Lean first
  pass (11 bullets/6 roles) overflowed 2pp/~7 lines; per §6 dropped `server` role +
  `win_retention` (90% still in summary) + `ot_access` in one edit → 1 page (exit 0),
  2 lines free. `selection_gap` empty (no missed coverable terms) so no swap; coverage
  20% driven by McLean/HR-leaders/advisory content-gap terms the bank can't cover.
  Final: 8 bullets/5 roles. Output in git-ignored
  `output/mclean-company-inside-account-executive-2026-09-24/`.
- **2026-09-24** — **Tailored run: Ascensia Territory Business Manager (Scarborough).**
  Field-sales/BD JD → `bd` profile. First render overflowed 2pp/~12 lines; per §6
  dropped `server` role + one lowest-priority bullet each from thaifest/winnergy/
  lgchem/otsuka → 1 page. Added `win_ceo` back into the free line (market/competitive
  intelligence — a named JD duty). Final: 8 bullets/5 roles, 1 page (exit 0).
  Coverage 10% — low, driven by Ascensia/diabetes/territory content-gap terms the
  bank truthfully can't cover. Output in git-ignored `output/ascensia-territory-business-manager-2026-09-24/`.

- **2026-09-24** — **Model upgrade: Opus 4.8 → Opus 5 (default "best" tier).**
  User asked why generation is slow; while explaining the pipeline, confirmed
  Opus 5 is now available and asked to upgrade. Verified `claude-opus-5`
  resolves and priced it via the claude-api skill (same $5/$25 per 1M as
  4.8) before switching. Changed: `resume-gen` (_MODEL_FLAGS default),
  `web/app.py` (TIERS["best"]), `scripts/eval_run.py` (_DEFAULT_B + judge
  subprocess call), `scripts/session_cost.py` (added pricing row, kept the old
  one). Docs: README.md, TECH_SPEC.md, web/README.md. Rebuilt Docker image
  (scripts/ changed) and reran full test suite (65 passed). Did not touch
  historical log entries, TODO.md's completed checklist item, or the
  eval_run label-derivation test (arbitrary valid model string, not the
  default).
- **2026-09-24** — **Tailored resume: McCarthy Tétrault, Business Development
  Specialist (Toronto law firm / professional-services BD seat)** (draft).
  `output/mccarthy-bd-specialist-2026-09-24/` → **1 page (exit 0)**. Profile
  **bd** (market presence, client relationships, go-to-market, competitive/
  business intelligence, sponsorships, marketing materials). First render (14
  bullets incl. server) overflowed ~14 lines (exit 3); one §6 edit dropped the
  `server` additional role + the lowest-priority bullet from each role
  (`win_engagement`, `lg_sourcing`, `ot_clinical`, `tf_infrastructure`) and
  `hl_engagement` (its 100% only lived on the impact line) → 1 page, 0 lines
  free (9.5pt slack). Final: 9 bullets / 5 roles
  (thaifest·winnergy·lgchem·otsuka·boots). Coverage 44%; `selection_gap`
  (professional services / client service / existing clients / experience) left
  uncovered — all firm-specific phrasing, not literal words in any omitted
  bullet, so no worthwhile same-role swap (page also full). `omitted.md` written.
- **2026-09-24** — **Tailored resume: Consultus Digital, Growth Strategist
  (Healthcare Division — inbound/outbound BD sales seat)** (draft).
  `output/consultus-digital-growth-strategist-2026-09-24/` → **1 page (exit 0)**.
  Profile **bd** (healthcare + digital-marketing product credibility). First
  render (11 bullets incl. server) overflowed ~11 lines (exit 3); one §6 edit
  dropped the `server` additional role, `win_gtm_channels` (longest bullet),
  `win_engagement`, `tf_partnerships`→thaifest to 1, and `hl_engagement` → 1 page,
  3 lines free. Used the headroom to add `win_engagement` back verbatim (digital
  growth metric + re-backed `hl_engagement`) → still 1 page, 1 line free. Final:
  8 bullets / 5 roles (thaifest·winnergy·lgchem·otsuka·boots). Coverage 20%;
  `selection_gap` (crm, marketing plan, sales process) only in themes/generic
  words — no truthful swap renders them, left uncovered per §6. Docker Desktop
  had to be launched from WSL first.
- **2026-09-18** — **Tailored resume: Jerry.ai, Manager, Business Development &
  Partnerships** (draft). `output/jerry-business-development-manager-2026-09-18/`
  → **1 page (exit 0)** on the 2nd render. Profile **bd**. First render (13
  bullets, incl. server + 2 thaifest) overflowed ~10 lines (exit 3); one §6 edit
  cut the `server` additional role, `win_ceo`, `lg_xfn_kpi`, and thaifest→1
  bullet, landing 1 page w/ ~1 line free. Final cut: thaifest(tf_partnerships),
  winnergy(win_b2c/win_b2b/win_retention), lgchem(lg_sourcing/lg_stakeholders),
  otsuka(ot_access/ot_feasibility), boots(boots_frontline); highlights
  hl_retention+hl_experience. Coverage 20% (5/25); left selection_gap (mostly
  generic: growth/insights/business plans + "business kpis") unchased — no page
  room to re-add a 2-3 line bullet into ~19.7pt slack without reopening overflow.
  `omitted.md` written. Draft for human review; not submitted.
- **2026-09-18** — **Cover letter: TTC (Toronto Transit Commission), Project
  Coordinator** (draft, off the 2026-09-18 tailored resume below).
  `output/ttc-project-coordinator-2026-09-18/cover_letter.{pdf,docx}` → **1 page
  (exit 0, first render)**. Addressee "Hiring Team" (JD names no manager; reports
  to an unnamed "Manager, Transportation Strategy"); company Toronto Transit
  Commission, Toronto, ON. Culture mirror = public-sector/service register echoing
  TTC's mission ("create access to opportunity for everyone", safe/reliable/
  accessible service, "Moving Toronto, Connecting Communities", accountability to
  riders) — framing only. Proof leaned on ot_launch (scope/schedule/budget across
  R&D, regulatory, manufacturing, marketing, on time + full regulatory compliance)
  + win_portfolio ("20+ SKUs across four pipelines", budget/capacity) + ot_access
  (executive briefings); fit para tied cross-functional/regulated-industry
  coordination + MS Project/Excel/Power BI to the JD's project-control/budget-
  reconciliation/compliance asks. Metrics verbatim: "seven years", "20+ SKUs",
  "four pipelines". Signoff "Sincerely," (measured public-sector register). **Note
  the JD's explicit AI-tool prohibition** — this is a DRAFT the human must rewrite
  in their own words, not paste (re-flagged). No repo code/prompt/master touched.
- **2026-09-18** — **Tailored resume: TTC (Toronto Transit Commission), Project
  Coordinator — Transportation Strategy** (temp to ~Jan 2027; draft).
  `output/ttc-project-coordinator-2026-09-18/` → **1 page (exit 0)**, 3 lines free.
  Profile **pm** (renderer agreed: pm 72, top of the four) — JD is project-control/
  lifecycle work: budget/schedule control, project control & scheduling, status
  reports, procedure tracking/close-out, documentation, requirements gathering,
  stakeholder coordination, QA; PMP/CAPM an asset; MS Project/PowerBI named. First
  render 2 pp (~10 lines over, 10 bullets/6 roles incl. `server`); one §6 edit
  dropped `server` role whole + the two longest lowest-priority bullets
  (`win_process_design` ~5 lines, `lg_feasibility`) → 1 page. Final cut:
  thaifest(tf_infrastructure), winnergy(win_b2c, win_portfolio),
  lgchem(lg_xfn_kpi), otsuka(ot_launch, ot_access), boots(boots_frontline);
  highlights hl_gpa + hl_experience + hl_skus. No exit-0 swap: selection_gap was
  `ai tool`/`process`/`support`/`service` — "ai tool" deliberately NOT chased
  (this employer explicitly prohibits AI-produced application materials, so
  surfacing "AI tools" is a liability), "process" only literally covered by the
  ~5-line `win_process_design` that won't fit 3 free lines, rest generic single
  words. Coverage 8% — content_gap is TTC/transit proper-noun vocab the bank has
  nothing on. Also trimmed `AI tools (ChatGPT, Claude Code)` out of the Tools
  skill group for the same anti-AI-context reason; projects section omitted
  (AI-résumé-generator undesirable to foreground here). `omitted.md` written.
  **Note the JD's AI-use prohibition** — flagged to the user; this is a DRAFT the
  human must rewrite in their own words, not paste. `master.yaml`/code/prompt
  untouched.
- **2026-09-17** — **Tailored application: City of Toronto — Senior Health
  Information Analyst (Toronto Public Health)** (draft).
  `output/cityoftoronto-senior-health-information-analyst-2026-09-17/`.
  Resume **1 page (exit 0)** after one overflow trim (first render 2 pp, ~9 lines
  over). Profile **pm** (renderer's suggested profile agreed: pm 61). Genuinely
  low-match posting — a health-informatics/biostatistics role (iPHIS, Panorama,
  SAS/R/STATA, ArcGIS, surveillance data) that master.yaml has no content for;
  coverage 32%, mostly `content_gap`. Final cut: thaifest(tf_infrastructure),
  winnergy(win_process_design, win_ceo), lgchem(lg_xfn_kpi, lg_patient_access),
  otsuka(ot_launch), boots(boots_frontline). §6 cuts: dropped `server` role +
  win_portfolio + ot_regulatory. No coverage swap taken (only ~1 line free; the
  one omitted bullet with literal "data", win_retention, is weaker evidence than
  win_ceo — not worth trading per §6). Cover letter **1 page (exit 0, first
  render)**, public-sector/service register; proof on lg_xfn_kpi (KPI reviews →
  recommendations) + win_process_design (data workflow + continuous improvement);
  verbatim "seven years", "GPA 3.9". omitted.md written.
- **2026-09-16** — **Cover letter: ISN, Associate (BD program)** (draft).
  `output/isn-bd-associate-2026-09-16/cover_letter.{pdf,docx}` **1 page (exit 0,
  first render)**. Grounded only in that folder's `instance.yaml`. Addressee
  "Hiring Team" (JD names no manager); company ISN, Toronto, ON. Mirrored ISN's
  "success is powered by our people" / collaborative, growth-minded, rotational
  culture in framing only. Verbatim metrics carried over: "seven years", "90%
  repeat-order rate", "four modern-trade chains". Proof leaned on hl_retention +
  win_b2c; fit para on win_ceo (CEO briefing) + lg_stakeholders. No new claims.

- **2026-09-16** — **Tailored resume: ISN, Business Development Associate**
  (draft). `output/isn-bd-associate-2026-09-16/` → `resume.pdf`/`.docx`
  **1 page** (exit 0). Profile `bd` (SaaS BD rotational program — account
  growth, prospecting, exec/stakeholder engagement, customer service). First
  render overflowed by ~5 lines → dropped `server` (additional role) + trimmed
  `tf_outreach`/`win_ceo` in one edit → 1 page w/ 3 free lines → added `win_ceo`
  back (strong exec-engagement evidence, still fits, 2 free lines). Final cut:
  thaifest(tf_partnerships), winnergy(win_b2c/win_retention/win_ceo),
  lgchem(lg_stakeholders/lg_sourcing), otsuka(ot_access/ot_clinical),
  boots(boots_frontline); highlights hl_retention+hl_experience. Coverage 20% —
  residual gaps (`clients`, `training`, `customer service`) are content the bank
  has no literal wording for; no worthwhile swap. `omitted.md` written.
- **2026-09-16** — **Cover letter: Toast, Field Sales** (draft, off the
  2026-09-16 tailored resume above). `output/toast-field-sales-2026-09-16/
  cover_letter.yaml` → `cover_letter.pdf` **1 page** (exit 0, first render). Per
  `prompts/tailor_cover_letter.md`: addressee "Hiring Team" (JD names no
  manager), company Toast, location Niagara Falls Region ON. Culture-mirrored
  Toast's consultative/relationship-driven field sales + "hungry to build and
  learn" AI value — leaned the fit para on the instance's `AI tools (ChatGPT,
  Claude Code)` skill (genuine, not manufactured). Proof para = `win_b2c`
  (first B2C channel from scratch, four modern-trade chains, 10+ SKU line) +
  `win_retention` (90% repeat-order) + `lg_sourcing` (sourced intl partners
  from scratch); every metric verbatim from `instance.yaml`, no new scope.
  Signoff "Warm regards," to match Toast's warm register. Draft only — flagged
  for human review, not submitted.

- **2026-09-16** — **Tailored run: Toast, Field Sales / Territory Account
  Executive** (Niagara Falls region; restaurant SaaS field sales — self-source
  prospects, own the full sales cycle initial-call-to-close, demos/consultative
  solutioning, Salesforce CRM, negotiate at all decision levels, competitive
  positioning; AI-friendly culture). Output
  `output/toast-field-sales-2026-09-16/` → **1 page** (exit 0, lines_free 3 /
  slack 43.7pt). Profile **bd** (unambiguous sales/BD; kept bd over the screen's
  `pm`-nudge — pm 50/bd 45 is generic-word noise on a plainly sales JD). First
  render overflowed 2 pp (~10 lines) with 12 bullets / 6 roles incl. `server`;
  one §6 edit dropped `server` role whole + lowest-priority bullets
  (`tf_partnerships`, `win_ceo`, `lg_xfn_kpi`, `ot_access`) → 1 page / 7 bullets
  / 4 lines free. Then added `win_ceo` back into the free room (competitive-
  landscape bullet maps directly to the JD's "understand the competitive
  landscape / position Toast") → final 8 bullets, 1 page. Coverage 16% —
  expected: the JD is dominated by Toast-specific proper nouns (`toast`,
  `restaurant`, `field sales`, `total targeted cash`…) the bank has nothing on;
  `selection_gap` residue is generic single words ("build", "process") or
  tense-mismatch near-misses ("Built relationships"), so no worthwhile swap.
  Final roles: thaifest (1, Canadian anchor §3b), winnergy (3), lgchem (2),
  otsuka (1), boots (1, timeline §3a); `server`/`yorkta`/`projects` omitted.
  Draft only — flagged for human review.

- **2026-09-16** — **Tailored run: Metabolite Clinic, Physician Liaison**
  (Ontario/remote virtual specialty clinic; healthcare BD, physician/clinic
  outreach, referral-network growth, relationship-building, conference/
  sponsorship coordination, metric tracking/monthly reports; medical-device/
  pharma-sales an asset). Output
  `output/metabolite-physician-liaison-2026-09-16/` → **1 page** (exit 0,
  lines_free 1 / slack 19.7pt). Profile **bd** (JD is provider outreach +
  relationship/referral growth; kept bd over the screen's `general`-nudge tie —
  bd 53/general 58 is generic-word noise). First render overflowed 2 pp (~11
  lines) with 12 bullets / 6 roles incl. `server`; one §6 edit dropped `server`
  role whole + lowest-priority bullets (`tf_outreach`, `win_ceo`, `lg_xfn_kpi`,
  `ot_access`) → 1 page / 7 bullets / 3 lines free (coverage 32%). Then §6
  Exit-0 add-move: swapped `tf_outreach` back into the free room (its bd text
  literally contains "outreach", genuinely on-point for an outreach role) →
  coverage 32%→40% (10/25), "outreach"/"clinic outreach" moved gap→covered,
  still 1 page (1 line free, exit 0). Residual selection_gap
  "access"/"expanding access" only closable by `lg_patient_access` (~5 lines,
  won't fit 1 free line) — left uncovered per §6. Final: thaifest
  (tf_partnerships, tf_outreach), winnergy (win_b2c, win_retention), lgchem
  (lg_sourcing, lg_stakeholders), otsuka (ot_clinical), boots (boots_frontline);
  highlights hl_retention + hl_experience; 3 bd/general skill groups; projects
  omitted (JD is outreach, not systems-building). `omitted.md` written. Draft
  only, not submitted. `master.yaml`/code/prompt untouched.
- **2026-09-12** — **Tailored run: Apotex, Trade Relations & Strategic
  Partnerships (Canadian pharma; channel/distribution management, wholesaler/
  distributor/strategic-partner relationships, partner scorecards & business
  reviews, business cases/financial analyses, cross-functional coordination,
  5–7 yrs pharma commercial).** Output `output/apotex-trade-relations-2026-09-12/`
  → **1 page** (exit 0, lines_free 0 / slack 9.5pt), JD coverage 36% (9/25).
  Profile **bd** (kept over the screen's `pm` nudge — 81 vs 76, small; role is
  literally Trade Relations & *Strategic Partnerships*). First render overflowed
  ~5 lines with 9 bullets + `server`; dropped the `server` additional role whole
  per §6 rule 1 → landed 1 page in 2 renders. Final: thaifest (tf_partnerships),
  winnergy (win_b2c/win_b2b/win_retention), lgchem (lg_sourcing/lg_xfn_kpi),
  otsuka (ot_access), boots (boots_frontline); highlights hl_experience +
  hl_retention; 4 bd/general skill groups. lines_free 0 → no §6 selection-gap
  swap possible (would overflow), left as-is. Same 8-bullet shape as the prior
  09-10 Apotex draft, but bullet text copied **verbatim** from master (the 09-10
  instance had lightly-edited win_b2c/lg_sourcing text). Draft only, not
  submitted. No code/prompt/master changes.
- **2026-09-11** — **Tailored run: Apex, Business Development & Client Relations
  Manager (occupational-health services; sales strategy, prospecting, quotes/
  tenders/RFPs, contract negotiation, CRM, account growth, senior-mgmt reporting;
  7 yrs health business + 3 in sales).** Output
  `output/apex-bd-client-relations-2026-09-11/` → **1 page** (exit 0, lines_free
  0 / slack 9.5pt). Profile **bd** (kept over the screen's generic `pm`/`general`
  nudge — scores near-tied 39–44, and the role is literally a BD/client-relations
  sales manager). First render overflowed 2 pp (~12 lines / 143pt over) with 13
  bullets / 6 roles incl. `server`; one aggressive §6 edit dropped `server` role
  whole + lowest-priority bullets (`win_ceo`, `win_portfolio`, `lg_xfn_kpi`,
  `tf_infrastructure`) → 1 page / 8 bullets across 5 roles. Every core role kept
  ≥1 bullet + dates; boots/thaifest anchors retained. No swap-back (lines_free 0;
  selection_gap only generic "services"/"deliver"/"growth"/"health services").
  Coverage 28%; content_gap is Apex/occupational-health proper-noun vocab
  ("employee health", "client wins/joy") the bank can't back — not invented.
  Projects omitted (JD values selling/CRM over building). `omitted.md` written.
  Draft only, not submitted. `master.yaml` untouched.
- **2026-09-11** — **Cover letter: LHSC Research Institute, Research Business
  Development Manager.** `output/lhsc-research-bd-manager-2026-09-11/cover_letter.pdf`
  → **1 page** (exit 0, first render). Addressee "Hiring Team" (JD names no
  manager). Grounded only in that folder's `instance.yaml`: 4 paras (hook /
  proof = LG Chem partner sourcing + Winnergy 20+ SKU budget / clinical-fit +
  M.S. GPA 3.9 + PMP / close). Metrics verbatim ("seven years", "20+ SKUs",
  "GPA 3.9"). Culture mirror: institutional/mission-driven register echoing
  LHSCRI's 150-year legacy, "research where care is delivered", patient-and-
  family centered care — framing only, no manufactured fit. Draft for human
  review; not submitted.
- **2026-09-11** — **Tailored run: LHSC Research Institute, Research Business
  Development Manager (industry-sponsored research, commercialization/licensing,
  sponsored-research agreements, multi-stakeholder partnerships, financial mgmt;
  healthcare/GCP domain).** Output `output/lhsc-research-bd-manager-2026-09-11/`
  → **1 page** (exit 0, lines_free 0 / slack 9.5pt). Profile **bd** (kept over
  screen's suggested `pm`/`general` — the role is literally BD Manager: partner
  sourcing, agreements, revenue/collaborations; PM/ops words inflate the generic
  scorer). **Exercised the §6 core-role floor fix (What's next #0):** first render
  overflowed 2 pp (~12 lines) with 12 bullets / 6 roles incl. `server`; one §6
  edit — dropped `server` role whole, trimmed winnergy 4→3, otsuka 2→1, thaifest
  2→1, and the now-unbacked `hl_retention` → 1 page / 8 bullets across 5 roles.
  **Every core role (winnergy/lgchem/otsuka) kept ≥1 bullet + dates; boots/thaifest
  timeline anchors retained** — floor protection held. No swap-back (lines_free 0;
  selection_gap only generic "research"/"research business", thin in bank).
  Coverage 32% (content_gap is LHSC/research-institute/agreements terms the bank
  can't back — not invented). Draft only.
- **2026-09-11** — **Tailored run: Cardinal Health Canada, Supplier Relations
  Manager (Marketing team; supplier partnerships, retention, negotiation,
  onboarding via project plans, stakeholder influence, healthcare distribution).**
  Output `output/cardinalhealth-supplierrelationsmanager-2026-09-11/` → **1 page**
  (exit 0, lines_free 0 / slack 9.5pt). Profile **bd** (kept over screen's
  suggested `pm` 65-vs-`bd` 55 — role core is supplier BD/retention/negotiation,
  not delivery; PMP + M.S. PM + cross-functional signals still present). First
  render overflowed 2 pp (~5 lines) with 10 bullets across 6 roles incl.
  `server`; one §6 edit (drop `server` role entirely + trim thaifest to
  tf_partnerships) → 1 page / 8 bullets w/ 2 lines free; then swapped in
  `lg_stakeholders` (stakeholder-influence + retention = core JD ask) using the
  free room → still exit 0, 9 bullets. selection_gap only generic near-misses
  (`health canada`/`health`/`program`) — not chased per §6. Projects section
  omitted for space.
- **2026-09-10** — **Tailored run: Qualicare Toronto West, Business Development
  Manager (home care, healthcare referral partnerships).** Output
  `output/qualicare-business-development-manager-2026-09-10/` → **1 page** (exit 0,
  lines_free 0 / slack 9.5pt). Profile **bd** (JD = healthcare referral-partner
  development, revenue/territory growth, pipeline + CRM reporting, market
  intelligence, social media). Kept bd over the screen's near-tie `pm` 59-vs-`bd`
  58 — role core is partnerships/relationship growth, not delivery. First render
  overflowed 2 pp (~6 lines over) with 10 bullets across 6 roles incl. `server`;
  one edit per §6 (drop `server` role entirely + lowest-priority `win_ceo`) →
  1 page, 8 bullets. selection_gap `social media` (win_engagement covers it) left
  uncovered — no room to swap (slack <1 line). `omitted.md` written. Draft only.
- **2026-09-10** — **Tailored run + cover letter: Apotex Inc., Manager, Trade
  Relations & Strategic Partnerships (Toronto, Canadian pharma).** Output
  `output/apotex-trade-relations-2026-09-10/` → **1 page** resume (exit 0,
  lines_free 0 / slack 9.5pt) + **1 page** cover letter (exit 0, first attempt).
  Profile **bd** (JD = trade relations / channel & distribution management /
  strategic partnerships / partner-performance monitoring / business cases &
  analytics, Canadian pharma). Kept bd over the screen's `pm` 72-vs-`bd` 65
  suggestion — the role core is partnerships/trade/distribution, and the pm
  signal is execution/coordination boilerplate the bd bullets already carry
  (lg_xfn_kpi). First render overflowed hard (2 pp, ~12 lines / 143pt over) from
  a 13-bullet/6-role first pass; one aggressive §6 cut dropped `server`
  (additional role) + the lowest-priority bullet from each role
  (`tf_infrastructure`, `win_portfolio`, `lg_intelligence`, `ot_regulatory`) +
  `hl_skus` (dropped with `win_portfolio` so its 20+ SKUs number never floats) →
  1 page, 0 lines free. No exit-0 swap: slack 9.5pt (<1 bullet) leaves no room,
  and the `selection_gap` terms are either already covered ("partner performance"
  by win_retention) or would mean trading the more-central `ot_access` distribution
  bullet for `ot_regulatory` (weaker for a trade role, §6 anti-pattern). Final:
  8 bullets / 5 roles — thaifest(tf_partnerships), winnergy(win_b2c, win_b2b,
  win_retention), lgchem(lg_sourcing, lg_xfn_kpi), otsuka(ot_access),
  boots(boots_frontline); highlights hl_experience + hl_retention. Coverage 36%;
  residual `content_gap` is Apotex/trade-relations proper-noun vocab (trade
  relations, self-distributing customers, business cases, strategic partners) the
  bank has nothing on — not a selection miss. Note: this run confirms the §6
  core-role floor fix behaviorally — the big cut trimmed otsuka to its single
  `ot_access` bullet and kept the role + dates, never zeroing it. Cover letter
  mirrors Apotex's mission-driven "affordable access to medicines" + Integrity/
  Teamwork register; proof leans on win_b2c/win_retention (90% verbatim) +
  lg_sourcing/lg_xfn_kpi, fit on the pharmacist/regulated-environment angle. All
  metrics verbatim. `omitted.md` written. Both PDFs draft-only, not submitted.
  `master.yaml` untouched.
- **2026-09-10** — **Cover letter drafted for Demant BDM run.** Wrote
  `output/demant-business-development-manager-2026-09-10/cover_letter.yaml` per
  `prompts/tailor_cover_letter.md`, grounded only in that run's `instance.yaml`.
  Addressed "Hiring Team" (JD names no manager), company Demant, Ontario. Mirrored
  the JD's energetic/dynamic, relationship-first hearing-healthcare tone; leaned on
  the pharmacist/clinical-adoption background for the audiologist-facing fit angle.
  All metrics verbatim (90%, seven years, 20+ SKUs, four modern-trade chains).
  `resume-gen cover` → exit 0, 1 page. Draft only; no repo code touched.
- **2026-09-10** — **Bug fix: overflow loop could drop a whole core role
  (`prompts/tailor_resume.md` §6, step 2).** Found via user question about the
  Richemont run below: the floor-protection rule ("never remove the last
  remaining bullet") only named `boots` and `thaifest`, so the loop was free
  to zero out `otsuka`'s last bullet on a 2nd cut — which silently dropped
  Otsuka's entire header/dates too, opening an unexplained ~2017–2019 gap on
  the resume (worse than staying slightly over on lines). Fixed the wording to
  cover every role in `experience` (explicitly calling out `winnergy`/
  `lgchem`/`otsuka` alongside the existing two), so every core role now keeps
  at least one bullet + its dates no matter how tight the page gets. No
  `master.yaml` change; prompt-only fix. Not yet exercised on a live run —
  worth confirming on the next tight-fit tailoring run that a role never
  disappears outright.
- **2026-09-10** — **Resume tailored: Richemont, Client Development Manager**
  (`output/richemont-client-development-manager-2026-09-10/`). Non-interactive
  run. Profile **bd** (JD = luxury-retail client development / CRM / loyalty /
  retention / relationships; coverage screen nudged `pm` 37 vs `bd` 33 but the
  qualitative read is clearly client/account-growth, kept bd). First render
  overflowed 2pp (~5 lines over); one §6 cut dropped `server` (additional) +
  the whole low-relevance `otsuka` role → 1 page w/ 6 lines free. Swapped
  `tf_infrastructure` (prospect databases / outreach infra) into thaifest to
  close the `client databases`/CRM selection_gap → coverage 28%→32%, 1 page,
  4 lines free (exit 0, 3 renders). Final roles: thaifest(3), winnergy(3),
  lgchem(2), boots(1). `omitted.md` written. Draft for human review.
- **2026-09-10** — **Cover letter drafted: Neighbourly Pharmacy, Manager,
  Strategic Partnerships & Specialty Pharmacy.** Ran `prompts/tailor_cover_letter.md`
  against the existing tailored instance in
  `output/neighbourly-strategic-partnerships-2026-09-09/`. Wrote
  `cover_letter.yaml` (4 paras, addressee "Hiring Team", healthcare-commercial
  register mirroring the JD's patient-access/compliance/influence/AI-tools
  signal), grounded only in the instance — lg_sourcing + win_b2c/win_portfolio
  for partnerships/procurement, ot_regulatory/ot_access + lg_xfn_kpi for
  compliance-and-access & cross-functional influence, 90% retention / 20+ SKUs /
  10+ SKU / four modern-trade chains / seven years / GPA 3.9 reproduced verbatim.
  `resume-gen cover` → exit 0, 1 page on first render. Draft only, for human
  review before sending.
- **2026-09-09** — **Tailored run: Neighbourly Pharmacy, Manager, Strategic
  Partnerships & Specialty Pharmacy (Canada, national specialty-pharmacy
  growth).** Non-interactive `prompts/tailor_resume.md` run against a JD heavy on
  strategic brand partnerships, procurement/vendor negotiation, reimbursement/
  PSPs/patient access, regulatory & ADR compliance, cross-functional influence,
  and analytical/AI tools. Profile **bd** (kept over the renderer's `pm` 59-vs-
  bd 50 suggestion — the title and top accountability are Strategic Partnerships
  & BD; the pm signal is procurement/ops/regulatory language, which the per-bullet
  picks already carry via lg_xfn_kpi/ot_regulatory). Docker Desktop was down —
  launched from WSL, daemon up ~20s, image already built. 3 renders: first
  2 pages (~12 over, 12 bullets/6 roles) → one §6 cut dropped `server`
  (additional) + `tf_infrastructure` + `win_b2b` (redundant with `lg_sourcing`) +
  `lg_stakeholders` + `ot_access` → 1 page, 2 lines free; swapped `ot_access` back
  in to cover the JD's "patient access" selection_gap → 1 page, 0 lines free
  (exit 0). Final: 8 bullets / 5 roles — thaifest(tf_partnerships),
  winnergy(win_b2c, win_portfolio), lgchem(lg_sourcing, lg_xfn_kpi),
  otsuka(ot_regulatory, ot_access), boots(boots_frontline); highlights
  hl_experience/hl_skus/hl_retention. Coverage low (8%): residual gap is
  specialty-pharmacy/procurement/PSP proper-noun vocab the bank has nothing on
  (`content_gap`), not a selection miss — enrichment candidate for
  [[raise-coverage-by-enriching-master]] if the user has real specialty-pharmacy
  experience. Output `output/neighbourly-strategic-partnerships-2026-09-09/`.
  Draft only, not submitted. `master.yaml` untouched.
- **2026-09-05** — **Cover letter: B. Braun of Canada, Project Manager I.**
  Non-interactive `prompts/tailor_cover_letter.md` run over the existing
  `output/bbraun-project-manager-2026-09-05/` instance. Addressee "Hiring Team"
  (JD names no manager); culture mirror = B. Braun's "Sharing Expertise" /
  eliminating-preventable-treatment-errors safety mission. 4 paras (hook =
  PMP + seven years pharma/medtech; proof = Otsuka full-lifecycle launch on
  time & Thai FDA compliance + Winnergy first B2C channel/vendor negotiation +
  CEO briefing + "20+ SKUs across four pipelines"; fit = safety/regulatory
  rigor + LG Chem KPI reviews + Boots frontline; close). Every metric verbatim
  from instance. `resume-gen cover` exit 0, 1 page first attempt. Draft only —
  not submitted.
- **2026-09-05** — **Tailored run: B. Braun of Canada, Project Manager I
  (12-month contract, Mississauga, medical device).** Non-interactive
  `prompts/tailor_resume.md` run against a PM posting heavy on project lifecycle
  (scope/schedule/budget/milestones, reports to senior mgmt), vendor/consultant
  selection & negotiation, market/competitive research, product-management tasks
  (requirements/prioritization/cross-functional alignment), and go-to-market /
  campaign planning — 2+ yrs PM + marketing in healthcare, PMP preferred.
  Profile `pm` (coverage confirms suggested pm, score 62). 2 renders: first
  2 pages (~12 over, empty selection_gap) → one §6 edit dropped `server`
  (additional role) + `tf_infrastructure` + `win_portfolio` + `lg_intelligence`
  + `ot_access` → 1 page (~1 line free). No coverage swap (selection_gap empty;
  content_gap is all B.Braun boilerplate). Final cut: thaifest(tf_partnerships),
  winnergy(win_b2c, win_ceo), lgchem(lg_xfn_kpi, lg_sourcing), otsuka(ot_launch),
  boots(boots_frontline). Coverage 36%. Output in
  `output/bbraun-project-manager-2026-09-05/`. Draft only — not submitted.
- **2026-09-03** — **Tailored run: Galderma Manager, Virtual Sales & Channel
  Growth (Injectable Aesthetics).** Non-interactive `prompts/tailor_resume.md`
  run against a remote-Ontario dermatology/aesthetics sales-leadership + new-
  channel-development posting (coach a virtual sales team, partnerships/buying
  groups/educational institutions, contract negotiation, B2B, CRM/pipeline
  metrics, 7+ yrs). Profile `bd`. 3 renders: first 2 pages (~10 over) → one
  edit dropped `server` (additional) + `tf_outreach` + `win_b2b` +
  `lg_stakeholders` + `ot_clinical` → 1 page (~3 free); swapped `win_b2b` back
  for stronger B2B/partner-sourcing evidence → 1 page (~1 line free, exit 0).
  Coverage 44% and unmoved by the swap — remaining gaps are all `content_gap`
  (virtual sales, injectable aesthetics, buying groups, dermatology) the bank
  has nothing for; only `selection_gap` was generic "sales leadership" already
  carried by `win_team`. Final: thaifest(1)/winnergy(4)/lgchem(2)/otsuka(1)/
  boots(1), 9 bullets, no projects. Output in
  `output/galderma-virtual-sales-manager-2026-09-03/`. Draft only, not sent.
- **2026-09-03** — **Tailored run: Cryopak Business Development Manager.**
  Non-interactive `prompts/tailor_resume.md` run against a GTA/Ontario cold-chain
  packaging BD "hunter" posting (new-business pharma/biotech/life-sciences,
  prospecting/trade shows, consultative selling, CRM, regulated industries).
  Profile `bd`. 2 render attempts: first 2 pages (~7 over) → dropped `server`
  (additional) + `win_ceo` + `lg_stakeholders` in one edit → 1 page (~2 lines
  free, coverage 24%). Stopped at exit 0: `selection_gap` was only generic near-
  misses ("regulated industries", "industry") with no omitted bullet carrying
  those literal tokens, so no worthwhile swap. Final: winnergy (b2c/b2b/
  retention), lgchem (sourcing), otsuka (access), thaifest (partnerships), boots
  (frontline); highlights retention + 7yrs. Output: `output/cryopak-business-
  development-manager-2026-09-03/`. Draft only, no master edits.
- **2026-09-03** — **Tailored run: Beautifi Business Development Manager.**
  Non-interactive `prompts/tailor_resume.md` run against a Toronto fintech BD
  posting (Surgical/Fertility clinic partnerships, territory/account growth,
  onboarding, Salesforce discipline). Profile `bd`. 3 render attempts: first 2
  pages (~10 over) → dropped `server` (additional) + `win_portfolio`/
  `lg_xfn_kpi`/`ot_access` in one edit → 1 page (~2 lines free); swapped
  `win_portfolio` back (mirrors JD territory-prioritization + reinforces the
  20+ SKUs highlight) → 1 page, exit 0. Final: 9 bullets across thaifest,
  winnergy, lgchem, otsuka, boots. Coverage 24% — residual gap is
  Beautifi/fertility/funded-volume content the bank lacks (content_gap), not a
  selection miss. Draft only in `output/beautifi-business-development-manager-2026-09-03/`.
- **2026-09-03** — **Tailored run: Able Innovations Business Development
  Specialist.** Non-interactive run of `prompts/tailor_resume.md` against a
  Toronto medtech-startup BD posting (grants/proposals, cross-functional
  coordination, hospital demos, heavy NA travel). Profile `bd`. Docker Desktop
  was down — launched it, waited for the daemon, image already built. 3 render
  attempts: first render 2 pages (~5 over) → dropped `server` (additional) +
  `lg_sourcing` in one edit → 1 page, 3 lines free → swapped `lg_xfn_kpi` back
  in to cover cross-functional coordination → 1 page, exit 0. Coverage 32%
  (title/BD/account-mgmt covered; remaining gaps are grants/"strategic
  applications"/travel — genuine content_gap, not selection). Output in
  `output/able-innovations-business-development-specialist-2026-09-03/`. Draft
  only; no master edits.
- **2026-08-28** — **Web UI: duplicate-JD guard.** User asked (discussion,
  not a bug report) whether re-generating the exact same JD/company could be
  blocked. Talked through text-match vs company-name-match and warn vs hard-
  block; user picked JD-text (normalized) match with a warn-and-override UI.
  Added `_find_duplicate_jd`/`_normalize_jd` to `web/app.py`, wired into
  `_generate` (409 JSON on match, `?force=1` bypass), and a matching warning
  card + "Generate again anyway"/"View it in Drafts" controls in
  `web/templates/index.html`. See What's done for detail; What's next item 0
  for the still-needed real-browser click-through.
- **2026-08-28** — **Tailored run: BD Manager, senior-care provider** (relationship/
  referral-driven BD; unnamed client via recruiter, Canada, local travel).
  Non-repo-change; produced `output/seniorcare-bd-manager-2026-08-28/`. Profile
  `bd` (referral partnerships + healthcare-provider relationship-building — clear
  fit; ignored renderer's generic `pm` suggestion, scores 30–38). First render
  overflowed ~12 lines → one §6 cut (dropped `server` role + `tf_outreach`,
  `win_b2b`, `lg_sourcing`, `ot_clinical`) → 1 page, 4 lines free; then added
  `lg_sourcing` back (lgchem was thin at 1 bullet, strong partnerships evidence)
  → still 1 page (2 lines free), exit 0. Final: 7 bullets / 5 roles. `content_gap`
  all community/care/families vocab the bank has nothing on — not invented.
- **2026-08-28** — **Tailored run: Sentrex Stakeholder Partnerships Lead**
  (pharma PSP business development, Sentrex Health Solutions, Canada/hybrid).
  Non-repo-change; produced `output/sentrex-stakeholder-partnerships-lead-2026-08-28/`.
  Profile `bd` (client-facing pharma BD/partnerships — clear fit despite the
  renderer's near-tie suggestion of `pm`/`general`, scores 72–77). First render
  overflowed by ~12 lines → single large §6 cut (dropped `server` additional
  role + `tf_outreach`/`lg_xfn_kpi`/`ot_access`/`win_ceo`) → 1 page, 3 lines
  free. Swapped `win_ceo` back in (market intelligence + exec relationships,
  two thin JD sections) → still 1 page, 2 lines free. Final: 8 bullets across
  thaifest/winnergy/lgchem/otsuka/boots. Coverage 40%; residual `content_gap`
  is PSP/Sentrex proper-noun vocab the bank has nothing on (not invented).
  Cover letter rendered 1 page, mirrored Sentrex's proudly-Canadian,
  patient-access, relationship-driven register. Draft for human review.
- **2026-08-28** — **Tailored run: HATP Intake & Client Navigator** (community
  health / TNO-HATP, Toronto). Non-repo-change; produced
  `output/hatp-intake-navigator-2026-08-28/`. Profile `general` (generalist
  community-health coordination; renderer suggested `pm` 41 vs `general` 39 —
  close, kept general for the pharmacist/coordination summary framing). First
  render overflowed by ~3 lines → dropped `server` (additional role) per §6 →
  1 page, ~2 lines free. Coverage stays low (4%): `content_gap` is almost all
  community-health-navigator vocab (intake/care coordination/families/EMR) the
  bank has nothing on — a genuine pivot, not a selection miss; no worthwhile
  swap so left it. Cover letter mirrors the not-for-profit/"everyone belongs"
  register, 1 page. `master.yaml` untouched.
- **2026-08-27** — **`coverage.py`: requirement-level (mandatory/preferred/
  excluded) weighting for JD terms.** User asked that coverage scoring not
  treat every JD term as equally required — using French as the example: skip
  it entirely if the JD doesn't ask for it, discount it proportionately (not
  a flat halving) if it's "preferred", only score it at full weight if it's a
  genuine "must". Implemented generically (any JD term, not just language) via
  cue-phrase detection (`_MANDATORY_CUES`/`_PREFERRED_CUES`/`_NOT_REQUIRED_CUES`
  in `scripts/coverage.py`) scanned per sentence, with section-heading
  inheritance for "Requirements:"/"Nice to have:" bullet lists split across
  lines. `Keyphrase` now carries `level`/`weight`; `coverage_report`'s score
  is a weighted covered/total instead of a flat fraction; excluded terms
  (explicit "not required") are dropped from scoring and the gap lists
  entirely; `render_markdown` tags preferred-only gaps "(preferred)". Chose
  `PREFERRED_WEIGHT = 0.65` as the "not 50%" discount the user asked for —
  tunable if it needs adjusting after live use. Added 7 regression tests
  (`tests/test_coverage.py`); full suite 65/65 pass. Not yet exercised against
  a real JD in a live tailored run — worth eyeballing `coverage.md` on the
  next one to confirm the "(preferred)" annotations read naturally.
- **2026-08-26** — **Tailored run: VIP Client Coordinator — concierge medical
  clinic (Toronto, in-person; $60–75K)** —
  `output/concierge-clinic-vip-client-coordinator-2026-08-26/`. Profile **bd**
  (JD core is relationship management + client retention + care coordination in
  a healthcare setting; leaned on retention/relationship bullets over pm's
  scope/schedule framing, despite the screen suggesting pm on coordination
  keywords). First render 2 pages (~5 over) → cut `server` (additional role) +
  `win_ceo` + `ot_regulatory` in one edit → 1 page, 3 lines free → added
  `ot_regulatory` back (JD has a dedicated Quality & Compliance section) → 1
  page, ~1 line free (exit 0, 3 renders). Final: 5 roles / 8 bullets; highlights
  90% retention / 7 yrs / GPA 3.9. Coverage 24% — capped by JD term set full of
  "concierge/VIP/client-experience" phrases the bank has no content for
  (`content_gap`); `selection_gap` was only generic words, no worthwhile swap.
  Draft only; not submitted.
- **2026-08-26** — **Tailored run: Project Manager, PLM — FGF Brands (GTA, hybrid;
  CPG/bakery, product-launch coordination)** —
  `output/fgf-project-manager-2026-08-26/`. Profile **pm** (critical path of multiple
  concurrent launches, supplier/customer follow-up, packaging, supply-chain/manufacturing
  context, MS Office). Summary from `sum_pm`, nudged to add "suppliers, manufacturing,
  go-to-market timelines". First render 2 pages (~10 lines over); trimmed in one edit —
  dropped `server` (additional role, §6 first cut), `tf_partnerships` (thaifest→1),
  `lg_sourcing` (lgchem→1) → 1 page, exit 0. Final: 5 roles, 8 bullets (winnergy 3:
  b2c/b2b/portfolio; otsuka 2: launch/access; lgchem lg_xfn_kpi; thaifest tf_infrastructure;
  boots frontline), 3 highlights (7 yrs / GPA 3.9 / 20+ SKUs), pm skill groups. `slack_pt`
  9.5 (<1 line) so no `selection_gap` swap ("supply chain") fit — win_b2b already carries
  supply-chain evidence. Draft for human review.
- **2026-08-26** — **Tailored run: Business Development Manager, Foundation Health
  (Etobicoke/Ontario, healthcare referral BD)** —
  `output/foundation-health-business-development-manager-2026-08-26/`. Profile **bd**
  (referral relationships with physicians/hospitals/clinics, cold outreach, CRM
  pipeline, healthcare experience mandatory, multi-clinic Ontario expansion, AI-enabled
  platform). Summary front-loaded "healthcare"/"pharmacist by training" pulled from
  sibling summaries (no invented facts). First render overflowed 2pp (~12 lines over,
  12 bullets); one decisive §6 trim → dropped `server` (additional role) +
  `tf_infrastructure`/`win_retention`/`lg_xfn_kpi`/`ot_clinical`, and dropped
  `hl_retention` with `win_retention` so its 90% number never floats → exit 0, 1 page,
  ~1 line free. `selection_gap` only `["foundation health","health"]` (company name +
  generic word), no room for another 2-line bullet → no swap. Profile scores near-tied
  (bd 36 / dm 38); stayed bd as the right angle for a BD Manager role. Final: 7 bullets,
  5 roles (thaifest, winnergy, lgchem, otsuka, boots), 1 highlight (`hl_experience`).
  Draft only.
- **2026-08-26** — **Tailored run: Account Executive, Indeed (Toronto, sales/BD)** —
  `output/indeed-account-executive-2026-08-26/`. Profile **bd** (cold-call/hunt,
  pipeline to quota, account relationships, grow existing spenders, analytics
  reports). First render overflowed 2pp (~10 lines over, 12 bullets); one §6 trim
  → dropped `server` (additional role) + `tf_partnerships`/`win_engagement`/
  `lg_xfn_kpi`/`ot_clinical` → exit 0, 1 page, 4 lines free. Noticed the cut left
  the `hl_engagement` 100% number with no backing bullet, so added `win_engagement`
  back (also hits the JD's "social media"/"drive growth") → still 1 page, 2 lines
  free. JD is boilerplate-heavy: coverage 12% (3/25), `selection_gap` empty and
  `content_gap` all benefits/legal terms — no real swap to chase, left as-is.
  Profile scores near-tied (bd 46 / pm 48); stayed bd as the right angle for an AE
  sales role. Final: 8 bullets, 5 roles. Draft only.
- **2026-08-26** — **Tailored run: Business Development, Senior Helpers (in-home
  health care, referral sales)** — `output/senior-helpers-business-development-2026-08-26/`.
  Profile **bd** (build referral-source relationships, territory/outbound sales,
  healthcare-experience mandatory). First render overflowed 2pp (~12 lines over,
  11 bullets); one decisive §6 trim → dropped `server` (additional role) +
  `win_b2b`/`lg_sourcing`/`ot_access`/`tf_outreach` → exit 0, 1 page, 4 lines
  free. Swapped `win_b2b` back (institutional hospitals/clinics evidence, closest
  to the "health" selection_gap) → still 1 page, 2 lines free. Left generic
  `selection_gap` ("health","industry") uncovered — not worth a weaker bullet.
  Final: 7 bullets across thaifest(1)/winnergy(3)/lgchem(1)/otsuka(1)/boots(1), 2
  highlights (90% retention, 7 yrs). Draft only, human review pending.
- **2026-08-26** — **Tailored run: Sales Consultant, Metta Lifestyles (senior
  living, North York)** — `output/metta-sales-consultant-2026-08-26/`. Profile
  **bd** (hunter/full-cycle sales, build pipeline from scratch, referral
  networks, healthcare/pharma-preferred). First render overflowed 2pp (~11 lines
  over, 13 bullets); one decisive §6 trim → dropped `server` (additional role),
  `win_engagement`, `tf_outreach`, `ot_clinical` + the `hl_engagement` highlight.
  Second render exit 0, 1 page, `lines_free` 0 / slack 9.5pt — no room to swap
  back `selection_gap` terms ("environments","lead"), so left as-is. Final: 9
  bullets across thaifest(2)/winnergy(3)/lgchem(2)/otsuka(1)/boots(1), 2
  highlights (90% retention, 7 yrs), Tools group pulled from `tools_marketing`
  to surface JD-named MailChimp+PowerPoint+Excel. Coverage 20% — `content_gap`
  is all Metta-specific/benefits terms the bank has nothing on (not invented).
  Draft only.
- **2026-08-25** — **Cover letter: Strategy Lead, Research, Unity Health
  Toronto** — drafted `cover_letter.yaml` per `prompts/tailor_cover_letter.md`
  from the tailored instance. Addressee "Hiring Team" (JD names no manager; role
  reports to Senior Director, Strategy, Innovation & Partnerships). Culture
  mirror: measured, mission-oriented academic-healthcare register. Proof leans
  on ot_launch (prototype→launch, scope/schedule/budget, full Thai FDA
  compliance) + lg_xfn_kpi (KPI monitoring via monthly/quarterly reviews →
  maps to plan monitoring/evaluation); fit para uses win_ceo (CEO briefings),
  tf_partnerships, + pharmacist-by-training adjacency. Metrics verbatim
  ("seven years", GPA 3.9). `resume-gen cover` → **exit 0, 1 page** first try.
  PDF `output/unity-health-strategy-lead-research-2026-08-25/cover_letter.pdf`.
- **2026-08-25** — **Tailored run: Strategy Lead, Research (18-Month Contract),
  Unity Health Toronto** (research-institute strategic-plan implementation,
  governance, project plans/timelines/risk, exec briefing notes, x-fn
  stakeholder engagement, PMP an asset). Output
  `output/unity-health-strategy-lead-research-2026-08-25/` → **1 page** (exit 0,
  lines_free 1 / slack 19.2pt). Profile **pm** (renderer agreed: pm 65 vs
  general 60 / dm 52 / bd 49). First render overflowed ~12 lines (2 pp); one
  §6 cut pass dropped the `server` additional role + trimmed thaifest/lgchem/
  otsuka to their single strongest bullet + cut win_portfolio (and its
  dependent hl_skus) → 1 page but coverage thinned to 12%. Swapped win_portfolio
  back into the ~3 free lines (covers "initiatives"+"institutional" verbatim,
  genuinely strong PM evidence) → coverage 20% (5/25), confidence ok. Final cut:
  thaifest(tf_partnerships), winnergy(win_ceo/win_b2c/win_portfolio),
  lgchem(lg_xfn_kpi), otsuka(ot_launch), boots(boots_frontline); highlights
  hl_experience+hl_gpa. Remaining gaps are content_gaps (strategic plan,
  governance, website content) the bank has nothing on — left uncovered.
- **2026-08-25** — **Tailored run: Retail Pharmacy Representative (Encore
  Sales & Marketing, detailing Haleon Canada OTC brands to pharmacists,
  Toronto territory, full-time).** Output
  `output/encore-retail-pharmacy-rep-2026-08-25/` → **1 page** (exit 0,
  lines_free 2 / slack 31.7pt). Profile **bd** (renderer suggested pm 53 vs bd
  45 on keywords, but the role is field sales/relationship-building/scientific
  selling — bd is the right editorial call; pm score is boilerplate "plan/
  objectives/manage" noise). Summary blended bd + pharmacist-by-training angle
  (clinical evidence → adoption from KOLs/physicians/pharmacists). First render
  overflowed 2pp (~6 lines over); one §6 cut — dropped `server` (additional)
  whole + `win_ceo` + `tf_outreach` — landed 1 page. Left the 2-line-free
  `selection_gap` (consumer/brands/consumer-healthcare) uncovered on purpose:
  those are Haleon's company-blurb words, and swapping bd bullets for dm ones
  to chase them would read worse (§6). boots (retail pharmacist) kept — strong
  domain fit here, not just timeline. `omitted.md` written.
- **2026-08-25** — **Tailored run: Assistant Brand Manager, Professional
  (Dermalogica / Unilever, Canadian marketing team, Toronto/hybrid).** Output
  `output/dermalogica-assistant-brand-manager-2026-08-25/` → **1 page** resume
  (exit 0, lines_free 3 / slack 43.7pt). Profile **dm** (matches renderer's
  suggested dm; scores pm/dm tied 76). First render overflowed 2pp (~10 lines
  / 119pt over) — one §6 cut (dropped `server` role whole + `tf_press`,
  `lg_xfn_kpi`, `ot_clinical`) → 1pp. Coverage 56% (14/25); only `selection_gap`
  term was "assistant brand" (the JD title — uncoverable), rest are `content_gap`
  (skin care, visual merchandising — bank has nothing, not invented), so no swap.
  Winnergy carries the resume (3 dm bullets: B2C/SKUs, engagement, retention).
  Draft only — flagged for human review.
- **2026-08-25** — **Tailored run + cover letter: International Pharmaceutical
  Export & Business Development Manager (newly established Canadian pharma
  exporter, GTA/hybrid).** Output `output/pharma-export-bd-2026-08-25/` →
  **1 page** resume (exit 0, lines_free 0 / slack 9.5pt) + **1 page** cover
  letter (exit 0). Profile **bd**. First render overflowed hard (2pp, ~12
  lines / 143pt over) — one aggressive §6 cut (dropped `server` role +
  win_portfolio, lg_xfn_kpi, lg_stakeholders, ot_access; also dropped hl_skus
  since its backing bullet was cut) → 1pp w/ 2 lines free; added `lg_stakeholders`
  back into the slack to keep lgchem credible → final. Coverage 44% (11/25);
  `selection_gap` empty so no coverage swaps — all remaining gaps are true
  content gaps (finished-pharma/FDF, export docs/Incoterms, distributor network,
  payment terms, 2–8°C) the bank has nothing on. Enrichment candidate for
  [[raise-coverage-by-enriching-master]] if the user has real FDF-export
  experience to add. Final cut: winnergy (win_b2b, win_b2c, win_retention),
  lgchem (lg_sourcing, lg_stakeholders), otsuka (ot_regulatory), boots, thaifest.
- **2026-08-25** — **Tailored run + cover letter: Nestlé Health Science,
  Manager, Sales Analytics & Enablement (Medical Nutrition, North York /
  hybrid).** Output `output/nestle-sales-analytics-2026-08-25/` → **1 page**
  resume (exit 0, lines_free 2 / slack 31.7pt) + **1 page** cover letter (exit 0,
  first attempt). Profile **general** — JD is commercial/sales analytics &
  enablement (BI/reporting, KPIs, forecasting, stakeholder influence, Power
  BI/Excel/CRM, AI-enabled automation, cross-functional), spanning bd+pm rather
  than one angle; `profile.suggested` pm 67 (flat: 63/67/65/63), so kept general
  and pulled pm variants for the analytics bullets (`lg_xfn_kpi` pm =
  KPI/business-review bullseye, `win_portfolio` pm = portfolio planning) under a
  general label. Summary reworked to foreground turning sales/market/competitive
  data into insights+KPIs+decisions. First render overflowed 2 pp (~10 lines
  over) from a 12-bullet/6-role first pass; one §6 edit dropped `server`
  (additional role, first cut) + the lowest-priority bullet from
  winnergy/lgchem/otsuka (`win_b2c`, `lg_stakeholders`, `ot_access`) → 1 page, 4
  lines free; §6-exit-0 add-back restored `win_b2c` (flagship; JD explicitly
  wants "business acumen / commercial-performance drivers") → still 1 page, 2
  lines free. Final: 5 roles / 9 bullets — thaifest(1: tf_infrastructure),
  winnergy(4: win_ceo, win_b2c, win_portfolio, win_retention), lgchem(2:
  lg_xfn_kpi, lg_intelligence), otsuka(1: ot_clinical — medical-nutrition domain
  match for Nestlé Health Science), boots(1: boots_frontline); highlights
  hl_experience/hl_retention/hl_skus; skills = Strategy & Commercial Ops +
  Cross-Functional Leadership (KPI design & reporting, business analysis) +
  Tools (Power BI/Excel/Tableau/AI). No projects (page full at 6 roles) despite
  strong automation/AI fit — noted in `omitted.md` as worth a look. Coverage
  48% (12/25); remaining `selection_gap` ("insight generation", "data literacy")
  has no genuinely-better omitted bullet to swap (data-literacy/coaching not in
  the bank), so left uncovered per §6; `content_gap` is Nestlé/role boilerplate
  (sales analytics, analytics solutions, decision-support, company name). Cover
  letter mirrors Nestlé's people-focused, curious "changemaker" / data-driven-
  enablement register (signoff "Warm regards,"), proof leans on `lg_xfn_kpi`
  (KPI business reviews → stakeholder recommendations) + `win_portfolio` (20+
  SKUs, four pipelines) + `win_retention` (90%), fit on `ot_clinical`
  (medical-nutrition domain) — all metrics verbatim. `omitted.md` written.
  Both PDFs draft-only, not submitted. `master.yaml` untouched. Distinct from
  the same-day Nestlé Innovation & Renovation PM run below.
- **2026-08-25** — **Tailored run: Nestlé Canada, Innovation & Renovation
  Project Manager (12-mo contract, North York / hybrid).** Output
  `output/nestle-project-manager-2026-08-25/` → **1 page** (exit 0, 0 lines free
  / slack 9.5pt). Profile **pm** (`profile.suggested` agrees, pm 70 highest of
  58/70/63/63) — textbook stage-gate PM: scope/schedule/milestones, risk &
  roadblock removal, cross-functional value-chain coordination, process
  improvement, KPIs/dashboards, CPG. First render overflowed (2 pp, ~5 lines
  over) with server included; per §6 dropped `server` (additional role) +
  `lg_stakeholders` in one edit → 1 page w/ 2 lines free; §6-exit-0 add-back of
  `lg_stakeholders` (covers JD's repeated "consumer value chain") re-fit at 1
  page, coverage 44%→48% (11→12/25). Final: thaifest(tf_infrastructure),
  winnergy(win_b2c, win_portfolio), lgchem(lg_xfn_kpi, lg_stakeholders),
  otsuka(ot_launch), boots(boots_frontline) — 7 bullets, no projects/server.
  Cover letter mirrors Nestlé's "agility, courage, trust / challenge the status
  quo" register, 1 page. Remaining selection_gap ("consumer value", "process",
  "innovation") generic/covered; content_gap all Nestlé-specific (i&r, stage-gate
  process-improvement phrasing) — nothing in master to add without inventing.
- **2026-08-25** — **Tailored run: Toronto Metropolitan University / Rogers
  Cybersecure Catalyst, Project Coordinator, Training Programs (Brampton,
  hybrid).** Output `output/tmu-project-coordinator-2026-08-25/` → **1 page**
  (exit 0, lines_free 1 / slack 19.2pt — tight). Profile **pm**
  (`profile.suggested` agrees, pm 69 highest of 54/69/52/61) — JD is textbook
  project coordination: project plans/milestones/deliverables, progress tracking
  + data reporting, stakeholder updates, meeting/event coordination, CRM &
  participant databases, PM software/dashboards, and it explicitly wants a
  Project Management degree (her M.S. PM + PMP are a direct hit). First render
  overflowed 2 pages (~10 lines over) from a 12-bullet/6-role first pass; one §6
  edit dropped `server` (additional role, first cut) + the lowest-priority
  bullet from thaifest/winnergy/otsuka (`tf_partnerships`, `win_portfolio`,
  `ot_access`) + the `hl_skus` highlight (its 20+ SKUs number lived in the cut
  `win_portfolio`) → 1 page. Final: 5 roles / 8 bullets — thaifest(2:
  tf_infrastructure, tf_outreach), winnergy(2: win_b2c, win_ceo), lgchem(2:
  lg_xfn_kpi, lg_stakeholders), otsuka(1: ot_launch), boots(1: boots_frontline);
  highlights hl_gpa + hl_experience; no projects. `yorkta` (FinTech TA) never
  selected — JD is program/event coordination, not FinTech/finance/education.
  Coverage 28% (7/25); `selection_gap` = "training programs / university /
  education" — only omitted content touching those is `yorkta` (weak-relevance,
  grading-only), and with 1 line free a whole role wouldn't fit anyway, so no
  swap. `content_gap` is TMU/Catalyst boilerplate (company name, EDI/equity
  language, hiring-process copy) the bank has nothing on. Docker Desktop wasn't
  running at start — launched from WSL, engine up ~30s, image already built.
  Resume-only (no cover letter requested). `omitted.md` written. Draft only,
  not submitted. `master.yaml` untouched.
- **2026-08-25** — **Cover letter for the TMU/Catalyst Project Coordinator run
  above.** Wrote `cover_letter.yaml` per `prompts/tailor_cover_letter.md`,
  grounded only in that folder's `instance.yaml`. Addressee "Hiring Team" (JD
  names no hiring manager; "Reports To: Senior Manager, Small Business Programs"
  isn't an addressee), company "Rogers Cybersecure Catalyst, Toronto Metropolitan
  University", Brampton, ON. Culture mirror: institutional-but-innovative,
  mission-driven ("healthy democracies and thriving societies"), collaborative,
  career-focused — measured/service register. 4 paras: hook (PMP + seven years +
  M.S. PM GPA 3.9), proof (LG Chem KPI tracking/reporting + Thai Festival event,
  20,000+/150,000+ targets, 12 categories/5 tiers — all verbatim), fit (value-
  chain + CEO-briefing stakeholder story, Agile/Waterfall, Project Business
  Analysis + AI-enhanced delivery), close/CTA. **Rendered exit 0, 1 page on the
  first attempt** → `cover_letter.pdf` (+ `.docx`). Draft for human review, not
  submitted. `master.yaml` untouched.
- **2026-08-17** — **Coverage: close free selection gaps via summary wording.**
  User asked whether all matched JD keywords can fit on one page. Investigated
  `coverage.py`'s selection_gap vs content_gap split on a live run
  (sentrex-stakeholder-partnerships-lead): 3 of 25 unmatched terms were
  selection gaps, 2 real (`industry`, `industry relationships` — the `bd`
  summary dropped a word the `dm` summary kept for the same fact), 1 a false
  positive from `coverage.py`'s bag-of-words matching (`client meetings`
  matched an unrelated `yorkta` bullet's "meeting each deadline", not real
  content — left alone, not a real gap). Fixed the 2 real ones by rewording
  that instance's summary (kept truthful, no new claims) and added durable
  guidance to `prompts/tailor_resume.md` §4 so future runs catch this
  automatically. Re-rendered: 32%→40% coverage, still 1 page. `master.yaml`
  untouched (this was a wording fix, not a content-gap fix).
- **2026-08-17** — **Cover letter: AppLovin, Business Development Associate.**
  Wrote `cover_letter.yaml` grounded only in that run's `instance.yaml` →
  `resume-gen cover` exit 0, **1 page** on first render. Addressee "Hiring
  Team" (JD names no manager). Mirrored AppLovin's fast-moving, "win together /
  support of others", big-data culture in framing only; narrated the from-
  scratch B2C channel build (20+ SKUs, 100% engagement / 10K+ followers, 90%
  repeat-order rate) and the LG Chem market-intelligence/KPI through-line — all
  metrics verbatim from the instance, no new claims. Draft for human review,
  not submitted. `master.yaml` untouched.

- **2026-08-17** — **Tailored run: AppLovin, Business Development Associate
  (Toronto, Consumer/ad-tech performance-marketing team).** Output
  `output/applovin-business-development-associate-2026-08-17/` → **1 page**
  (exit 0, lines_free 0 / slack 9.5pt — tight). Profile **bd** (title-driven;
  `profile.suggested` leaned dm 46 vs bd 41, close/flat — kept bd for the
  "Business Development Associate" title match, pulling `dm` variants for the
  Winnergy e-commerce/campaign bullets since the JD explicitly rewards
  Consumer/e-commerce experience and data-driven campaign work). First render
  overflowed 2 pages (~7 lines over) from a 12-bullet/5-role first pass; one
  edit cut the lowest-priority bullet from each of thaifest/winnergy/lgchem/
  otsuka (`tf_outreach`, `win_portfolio`, `lg_sourcing`, `ot_clinical`) → 1
  page, exit 0. `server` (additional role) was never included even in the
  first pass — omitted from the start to stay lean, consistent with it being
  the lowest-priority content and the final page having 0 lines free. Final:
  5 roles / 8 bullets — thaifest(1: tf_partnerships), winnergy(3: win_b2c,
  win_engagement, win_retention), lgchem(2: lg_intelligence, lg_xfn_kpi),
  otsuka(1: ot_access), boots(1: boots_frontline); highlights hl_engagement/
  hl_retention/hl_skus; no projects. `yorkta` (FinTech TA) never selected —
  no relevance to an ad-tech/consumer BD posting. Coverage 32% (8/25);
  `selection_gap` empty; `content_gap` is almost entirely AppLovin-specific
  boilerplate (compensation language, company name, "own right" culture
  copy) the bank has nothing on — left uncovered per the truthfulness guard.
  `omitted.md` written. Draft only, not submitted. `master.yaml` untouched.
- **2026-08-17** — **Web UI: close the "fast tier can silently ship a 2-page
  resume" gap.** User asked to guarantee one-page output even under `--fast`.
  Root cause: `web/app.py`'s `_run_pipeline` gated `result["ok"]` on the
  `claude` CLI's own exit code only — but that code reflects whether the
  headless session *completed*, not whether the §6 overflow-trim loop actually
  reached one page (`tailor_resume.md` caps at 5 attempts and, if still >1
  page, just reports that in text — `resume-gen`'s exit code is `claude`'s raw
  `$rc`, per `resume-gen`'s `run_claude_and_log`). `scripts/eval_run.py`
  already knew not to trust that exit code for page count — it re-derives
  `page_count` from a deterministic re-render instead. Applied the same fix to
  the web UI: `_run_pipeline` now reads the real page count via the existing
  `_page_count()` (parses `resume.aux`'s `\lastpage@lastpage`) and only marks
  `ok: true` when it's 1; on overflow it emits an explicit log line and the
  frontend (`web/templates/index.html`) shows a distinct "Couldn't fit one
  page" card instead of quietly offering a 2-page download. Verified
  `_page_count` parsing against a synthetic 2-page `resume.aux` (returns `2`)
  and `python3 -m py_compile web/app.py`; **not yet exercised against a real
  overflow-cap run** (see What's next item 5) since that needs a paid `--fast`
  session that genuinely can't fit one page. Files: `web/app.py`,
  `web/templates/index.html`.
- **2026-08-17** — **Tailored run + cover letter: Sentrex Health Solutions,
  Stakeholder Partnerships Lead (PSP business development, Canada-wide travel).**
  Output `output/sentrex-stakeholder-partnerships-lead-2026-08-17/` → **1 page**
  resume (exit 0, lines_free 1 / slack 19.7pt) + **1 page** cover letter (exit 0,
  first attempt). Profile **bd** (JD is pure BD/partnerships: pharma
  manufacturer relationships, RFP positioning, conference/industry engagement,
  CRM & pipeline reporting, executive-level relationship building —
  `profile.suggested` disagreed, general 77/pm 73 highest, bd 72 close behind;
  kept bd since the JD's substance is textbook partnerships/BD, not PM
  delivery). First render overflowed 2 pages (~12 lines over) from a 12-bullet/
  6-role first pass; one edit dropped `server` (additional role, first per §6)
  + the lowest-priority bullet from thaifest/winnergy/lgchem/otsuka
  (`tf_outreach`, `win_ceo`, `lg_intelligence`, `ot_clinical`) → 1 page, exit 0.
  Final: 5 roles / 7 bullets — thaifest(1: tf_partnerships), winnergy(2:
  win_b2c, win_b2b), lgchem(2: lg_sourcing, lg_stakeholders), otsuka(1:
  ot_access), boots(1: boots_frontline); highlights hl_experience (7 yrs) +
  hl_retention (90%); no projects. `yorkta` (FinTech TA) never selected — no
  relevance. Coverage 32% (8/25); remaining `selection_gap` ("client meetings",
  "industry relationships", "industry") is thin/generic and there was only 1
  line of room, so no swap made. `content_gap` is almost entirely
  Sentrex/PSP-specific boilerplate (patient support programs, capability
  presentations, company name) the bank has nothing on. Cover letter mirrors
  Sentrex's "proudly Canadian", patient-outcomes-mission, collaborative
  register — proof paragraph leans on `win_b2c`/`win_b2b` (channel + B2B
  partner sourcing) and `lg_sourcing`/`lg_stakeholders` (international partner
  sourcing, account growth), reinforced by the 90% retention highlight; fit
  paragraph connects her Toronto-based `thaifest` partnerships work + two
  multinational pharma employers to Sentrex's cross-border PSP work. All
  metrics verbatim. `omitted.md` written. Both PDFs draft-only, not submitted.
  `master.yaml` untouched.
- **2026-08-12** — **Cover letter: University of Toronto, Special Projects
  Consultant (University HR) — ONE PAGE, exit 0 first render.** Wrote
  `output/university-of-toronto-special-projects-consultant-2026-08-12/cover_letter.yaml`
  grounded only in that folder's `instance.yaml`. Addressee "Hiring Team" (JD
  names no manager, only the AVP UHR office). Public-sector/institutional
  register: measured, service-oriented prose mirroring the JD's political
  acuity / discretion / consensus-among-senior-stakeholders signal. Proof =
  Otsuka end-to-end launch (scope/schedule/budget across R&D, regulatory, mfg,
  marketing, on time in full compliance) + LG Chem KPI business reviews →
  stakeholder decisions; metrics verbatim (seven years, GPA 3.9, up to CEO
  level). 1 render attempt, `cover_letter.pdf` (+docx) on disk. DRAFT.
- **2026-08-12** — **Tailored run: University of Toronto, Special Projects
  Consultant (University HR) — reached ONE PAGE.** Output
  `output/university-of-toronto-special-projects-consultant-2026-08-12/`. Profile
  **pm** (`profile.suggested` agrees, pm 60). JD is a PM-heavy HR admin role
  (project charters/work plans/milestone tracking, governance, risk & issue
  mgmt, change mgmt, research, dashboards, PMP preferred). Render 1: 6 roles /
  9 bullets incl. `server`, 2 pages (~5 lines over); one edit dropped `server`
  (§6.1) + trimmed thaifest to `tf_infrastructure` → 1 page, 2 lines free
  (coverage 24%); swapped `lg_intelligence` in verbatim (research/analysis
  evidence the JD rewards) → still 1 page, 0 lines free, exit 0. Final: thaifest
  (tf_infrastructure) / winnergy (win_b2c, win_portfolio) / lgchem (lg_xfn_kpi,
  lg_intelligence, lg_stakeholders) / otsuka (ot_launch) / boots (boots_frontline);
  highlights 7 yrs + GPA 3.9. `omitted.md` written. 3 render attempts. DRAFT.
- **2026-08-12** — **Tailored run: Pharma Medica Research (PMRI), Project
  Manager — reached ONE PAGE.** Output
  `output/pharmamedica-project-manager-2026-08-12/` (new slug; distinct from the
  earlier `pmri-project-manager-2026-08-12` cap-stop below). Profile **pm**
  (`profile.suggested` agrees, pm 44). Same CRO PM JD. **Leaner first pass than
  the prior run** — 6 roles / 10 bullets on render 1 (~9 lines over, not 18);
  one edit dropped `server` + `win_ceo` + `lg_stakeholders` + `ot_regulatory`
  → 1 page, 2 lines free (coverage 32%); swapped `win_ceo` back in verbatim to
  cover `selection_gap` "progress" (JD's core = keeping clients informed of
  trial progress) → still 1 page, 1 line free, coverage 36%. 3 renders total,
  exit 0. Final: 5 roles / 7 bullets — thaifest(1: tf_infrastructure),
  winnergy(3: win_b2c, win_portfolio, win_ceo), lgchem(1: lg_xfn_kpi),
  otsuka(1: ot_launch), boots(1: boots_frontline); highlights hl_experience/
  hl_gpa/hl_skus; no server, no projects. Remaining `selection_gap` "research"
  left uncovered (only ot_clinical carries it, ~2.5 lines, no room — generic
  single word per §6). `resume.pdf` + `resume.docx` current; `omitted.md`
  written. Draft only, not submitted. `master.yaml` untouched.
- **2026-08-12** — **Tailored run: Pharma Medica Research (PMRI), Project
  Manager (clinical trials / CRO, client-facing).** Output
  `output/pmri-project-manager-2026-08-12/` → **stopped at the 5-attempt cap,
  still 2 pages (~3 lines over)** — first render this run doesn't reach one
  page (§6/§6a). Profile **pm** (`profile.suggested` agrees, pm 44 highest of
  30/35/41/44) — JD is CRO project management: client comms on trial progress,
  study quotations/contracts, GCP, ERB documentation, scheduling/tracking
  systems, cross-divisional coordination. First render overflowed badly
  (~18 lines over, 15 bullets/6 roles) — one big edit dropped `server`
  (additional role) + the lowest-priority bullet from winnergy/lgchem/otsuka
  → 5 lines over; cut `tf_partnerships` + `hl_gpa` → 3 lines over; cut
  `win_ceo` → still 3 lines over (unchanged); cut `lg_stakeholders` (5th and
  final render under the cap) → still 3 lines over, unchanged. **Notable: the
  last three single-bullet cuts (each ~2-3 lines of source text) left
  `lines_over`/`overflow_pt` completely unchanged (3 / 27.0pt) across 3
  consecutive renders** — worth a follow-up look at whether `fit` estimation
  has a rounding floor or the LaTeX compiler isn't reclaiming space near a
  page-break boundary; not investigated further this run (out of scope, cap
  reached). Final content: 5 roles / 8 bullets — thaifest(1: tf_infrastructure),
  winnergy(2: win_b2c, win_portfolio), lgchem(1: lg_xfn_kpi), otsuka(3:
  ot_launch, ot_regulatory, ot_access), boots(1: boots_frontline); highlight
  hl_experience only; no projects section. `resume.pdf` is a viewable 2-page
  draft reflecting this final `instance.yaml` (§6a honored — last action was
  a render). `omitted.md` written. Reported to user as "cannot fit one page
  without further human trimming" per §6. Draft only, not submitted.
  `master.yaml` untouched.
- **2026-08-12** — **Cover letter: Precision AQ, Project / Portfolio Manager
  (HEOR / JCA).** Wrote `output/precisionaq-pm-2026-08-12/cover_letter.yaml` from
  the tailored `instance.yaml` fact bank → `cover_letter.pdf` **1 page, exit 0 on
  first render** (no tighten loop needed). Addressee "Hiring Team" (JD names no
  manager); location omitted (role is Vancouver/London, candidate Toronto).
  Culture mirrored: "from promises to proof, evidence to access" + start-up pace
  inside an established global org, client-facing partnership with Directors/VPs.
  4 paras (hook / proof: ot_launch + win_portfolio 20+ SKUs / fit: CEO-level
  stakeholders + monthly-and-quarterly reviews / close) — all claims traceable,
  metrics verbatim. Draft for human review, not submitted.

- **2026-08-12** — **Tailored run: Precision AQ (Precision Medicine Group),
  Project / Portfolio Manager, Evidence Synthesis & Decision Modelling / HEOR
  (JCA submissions).** Output `output/precisionaq-pm-2026-08-12/` → **1 page**
  (exit 0, lines_free 0 / slack 9.5pt — tight). Profile **pm**
  (`profile.suggested` agrees, pm 72 highest of 54/72/59/62) — JD is
  client-facing HEOR project/portfolio management: scope/schedule/budget,
  multi-stakeholder coordination, risk escalation, regulatory/JCA context, PM
  tools & templates. Coverage 20% (5/25); most `content_gap` terms are
  HEOR/JCA-specific vocabulary (evidence synthesis, decision modelling, HTA)
  the bank has nothing on — correctly left uncovered per §6, not invented.
  First render overflowed 2 pages (~17 lines over); one big §6 edit dropped
  `server` (additional role, first cut) + `tf_partnerships`, `win_team`,
  `lg_intelligence`, `ot_access` → still 3 lines over; two more single-bullet
  cuts (`win_ceo`, then `ot_regulatory`) closed it to 1 page on the 4th render
  (within the 5-attempt cap). No swap-back attempted — `lines_free` was 0 at
  exit 0, no room. Final: 5 roles / 7 bullets — thaifest(1: tf_infrastructure),
  winnergy(2: win_portfolio, win_b2c), lgchem(2: lg_xfn_kpi, lg_stakeholders),
  otsuka(1: ot_launch), boots(1: boots_frontline); highlights hl_experience/
  hl_gpa/hl_skus; projects section omitted (no room). Full omissions in
  `output/precisionaq-pm-2026-08-12/omitted.md`.

- **2026-08-12** — **Tailored run: Eli Lilly Canada, Patient Support Programs
  (PSP) role (Toronto, flexible/hybrid).** Output
  `output/lilly-psp-manager-2026-08-12/` → **1 page** (exit 0, lines_free 0 /
  slack 9.5pt — tight). Profile **pm** (`profile.suggested` agrees, pm 83 highest
  of 71/83/73/77) — JD is PSP strategy + operational delivery: cross-functional
  coordination (brand/medical/IT/legal/market access/finance), vendor & contract
  management, budget/financial tracking, KPI + Quarterly Business Reviews,
  timelines/dependencies, plus heavy patient-safety/quality/compliance and pharma
  domain. First render overflowed 2 pages (~12 lines over); one §6 edit dropped
  `server` (additional role, first cut) + `win_ceo`, `lg_intelligence`,
  `ot_regulatory` → 1 page. Final: 5 roles / 7 bullets — thaifest(1:
  tf_partnerships), winnergy(2: win_b2c, win_portfolio), lgchem(2: lg_xfn_kpi,
  lg_stakeholders), otsuka(1: ot_launch), boots(1: boots_frontline); highlights
  hl_experience + hl_gpa + hl_skus; no projects (dropped for space). `yorkta`
  never selected (FinTech, no relevance). Coverage 28% (7/25); `selection_gap` =
  "cross functional / market access / functional brand" — no room (0 lines free)
  and weak candidates (cross-functional already conveyed; swapping flagship
  `ot_launch` for `ot_access` just to surface "market access" would trade
  stronger evidence for a keyword), so no swap. `content_gap` is Lilly/PSP
  boilerplate (patient support programs, PSP vendor/strategy, company name,
  benefit program) the bank has nothing on. Docker Desktop wasn't running at
  start — launched from WSL, engine up ~20s, image already built. Resume-only (no
  cover letter requested). `omitted.md` written. Draft only, not submitted.
  `master.yaml` untouched.
- **2026-08-04** — **Tailored run: Loblaw Companies Limited, Product Owner,
  Healthcare Data Products (Brampton, ON).** Output
  `output/loblaw-product-owner-2026-08-04/` → **1 page** (exit 0, lines_free 0 /
  slack 9.5pt — tight). Profile **pm** (`profile.suggested` general 57 / pm 56 —
  flat, no real disagreement; JD is Product Owner + Business Analyst, Agile/Scrum
  backlog prioritization, cross-functional delivery, regulatory + healthcare, so
  pm is the right substantive angle — leaned the summary on "business analyst" +
  "translating business problems into requirements and prioritized delivery" to
  mirror the PO/BA language). First render overflowed 2 pages (~12 lines over);
  one §6 edit dropped `server` (additional role, first cut) + `win_ceo`,
  `ot_regulatory`, `lg_xfn_kpi` → 1 page. Final: 5 roles / 7 bullets —
  thaifest(1: tf_infrastructure), winnergy(2: win_b2c, win_portfolio), lgchem(1:
  lg_stakeholders), otsuka(2: ot_launch, ot_access), boots(1: boots_frontline);
  highlights hl_experience + hl_gpa. Coverage 32% (8/25); `selection_gap` = "data
  products / healthcare data / digital products / data" — generic and no room to
  add (0 lines free, 9.5pt slack), so no swap. `content_gap` is Loblaw/PO
  boilerplate (product owner, product backlog, company name, "top employers") the
  bank has nothing on. Docker Desktop wasn't running at start — launched it from
  WSL, waited for the engine, image already built. Cover letter (`cover_letter.yaml`)
  rendered 1 page on the first attempt — mirrors Loblaw's warm, community/
  healthcare-mission, CORE-values ("Live Life Well", care/ownership, customer-
  first) register; leans on `ot_launch` (end-to-end product dev, scope/schedule/
  budget, on-time, full regulatory compliance, Agile) + `win_portfolio` (20+ SKUs
  prioritization) as proof, and `lg_stakeholders` + `boots_frontline` (pharmacy-
  floor context) for fit. `omitted.md` written. Both PDFs draft-only, not
  submitted. `master.yaml` untouched.
- **2026-07-28** — **Non-interactive tailoring run: Abbott Diabetes Care —
  Product Manager (Consumer Digital Ecosystem, Mississauga).** New draft at
  `output/abbott-product-manager-2026-07-28/` — 1 page, exit 0, `validate` clean,
  `master.yaml` untouched. Profile **dm** (JD = consumer digital ecosystem,
  social/influencer, campaigns, content, CRO in a medical-device/regulated
  context; scorer nudged `bd` on generic-keyword bias but substance is dm). 3
  renders: first overflowed 2pp (~10 lines over) → cut `server` role +
  trimmed thaifest/lgchem/otsuka to 1 bullet each (one edit) → 1pp w/ 3 lines
  free → added `win_ai` back (genuinely-relevant AI-content bullet) → 1pp, 1
  line free. Final cut: thaifest(tf_outreach), winnergy(win_engagement/b2c/
  retention/ai), lgchem(lg_intelligence), otsuka(ot_clinical), boots(frontline);
  highlights engagement/followers/retention. Remaining selection_gap (conversion
  rate, digital/content performance) is CRO-specific — bank has nothing (all in
  content_gap), no worthwhile swap. `omitted.md` written. Distinct from the
  earlier same-day Abbott *Associate PM* run below.
- **2026-07-28** — **Abbott run re-fitted: JD coverage 32% → 56% (8/25 → 14/25),
  still 1 page, `validate` clean, `master.yaml` untouched (md5 matches the
  backup).** No LLM re-run — hand-edited `instance.yaml` + `resume-gen render`.
  Four changes, all verbatim-legal: (1) three already-selected bullets switched
  to a *different profile's* variant of the same bullet — `lg_xfn_kpi` dm→pm
  ("market share" spaced, not "market-share"), `win_engagement` dm→pm ("social
  programs"), `boots_frontline` general→bd ("promotional cycles, sales
  conversion"); (2) `win_retention` restored (its "communication plans …
  product launches" is the bank's only backing for the JD's plan/launch-plan
  language); (3) `omitted.md` rewritten to match. **All four languages kept** —
  an initial trim of German/French was reverted on user correction: the template
  joins languages with `\quad` onto ONE line, so dropping entries frees zero
  space (`slack_pt` 9.5 either way). Don't propose it again as a fit lever. **Key technique worth reusing:
  `validate.py:194` accepts ANY variant of a bullet id, not just the chosen
  profile's — so re-picking a variant is a free, truthful coverage lever the
  tailoring prompt currently under-uses** (prompt §"If a bullet has no variants
  entry for your chosen profile…" only covers the *missing*-variant case).
  Left uncovered on purpose: "product lines" (only backing is `win_b2c`'s bd
  variant, which would cost the 20+ SKU channel-breadth content — not worth one
  keyword). Page now has `lines_free: 0` (9.5pt slack). Cover letter left as-is
  — still truthful, no contradiction.

- **2026-07-28** — **Investigated the Abbott run's 32% JD coverage (8/25).
  Found a real scorer defect: `coverage.py` tokenizes hyphenated compounds as
  ONE token**, so a resume saying "market-share KPIs" / "medical-device" never
  matches the JD's spaced bigrams "market share" / "medical devices". Same for
  closed vs. open compounds ("healthcare" vs. "health care"). Four of the 25
  terms are false misses on that alone (market share, share growth, medical
  devices, health care) — and "medical devices" is *mis-filed as a content gap*
  ("not in your master.yaml") while appearing twice on the page. Fixing the
  tokenizer alone → 12/25 = 48%, no content change. Second finding: the
  `selection_gap` terms (plans, programs, product lines, business/product plan)
  exist in master only inside **pm-profile variants** of already-selected
  bullets, so `master_text()` pooling all profiles makes them look swappable
  when they aren't — matches the ⚠ that the deterministic pick was `pm` but the
  instance chose `dm`. Page is effectively full (`lines_free: 1`, 19.7pt slack),
  so any fix is a swap, not an addition. **No code changed yet** — see What's
  next item 2b for the proposed tokenizer fix.

- **2026-07-28** — **Generated tailored application: Abbott, Associate Product
  Manager (Coronary), Vascular** → `output/abbott-associate-product-manager-2026-07-28/`.
  dm profile; 1-page resume (9 bullets / 5 roles) + 1-page cover letter, both
  exit 0. Overflow loop cut server role + win_portfolio + tf_partnerships to fit;
  added ot_access back for the market-access/reimbursement theme. Output only — no
  code changes.

- **2026-07-28 (latest)** — **Web UI redesigned (":5000" front end).** Picked
  the "Blush Rosé, refined" direction from a three-option design deck (the
  other two — a dark operator console, and a paper/letterpress "atelier" where
  the résumé preview is the hero — were rejected as too big a break from the
  tracker sibling / too much new backend for now). Kept the palette; replaced
  the gradient band that ate the top third with a one-line header, made the
  paste box the top of the page, turned the streamed log into five named steps
  (mapping table in the template's JS, driven by `make_narrator()`'s phrases)
  with the raw log collapsed into the rail, and replaced the identical download
  pills with a file list carrying page count + size. New right rail shows the
  run's real numbers — JD coverage (+ the "you have this, it just didn't make
  the page" terms), page fit, cost — all *read* from files the pipeline already
  writes (`coverage.md`, `resume.aux`, `cost.json`); nothing is recomputed.
  Added a Drafts tab over a new read-only `GET /drafts`, a Best-quality/Fast
  tier switch (`?tier=`), and ⌘/Ctrl-Enter to run. Note the tier switch fixes a
  real bug: the web app hardcoded `--model claude-sonnet-5 --effort medium` into
  `RESUME_GEN_CLAUDE_FLAGS`, so every browser run silently used the *fast* tier
  regardless of the launcher's Opus/high default. Verified with a stub
  `resume-gen` (no LLM spend): narration → steps, `__RESULT__` payload, meta
  readers, `/drafts`, tier flags (default→opus/high, `?tier=fast`→sonnet/medium,
  env override still wins). `pytest` 58 passed. Web image is bind-mounted, so no
  Docker rebuild. **Not yet seen in a real paid run — check it on the next one.**
- **2026-07-28** — **Tailored application run: Abbott Trade Marketing
  Manager (Nutrition), Mississauga.** `output/abbott-trade-marketing-manager-2026-07-28/`
  — profile `dm`, resume hit 1 page on the second render (started 3 lines over,
  trimmed `lg_positioning` and `ot_agile`, dropped `server` from the initial
  draft since the page was already over without it). Cover letter rendered
  clean on the first attempt. Both are drafts pending human review; nothing
  submitted. No repo/pipeline changes.
- **2026-07-28** — **Model default decided + `--fast` flag shipped.**
  After the two evals (identical output on low-match `jd.txt`; Opus/high
  judge-preferred on high-match `jd_highmatch.txt`), kept Opus/high as the
  default and added `--fast`/`RESUME_GEN_FAST=1` → Sonnet 5/medium for
  routine/bulk/low-match runs (~60% cheaper, ~20% faster, identical output on
  low-match). Opus/medium deliberately not offered (measured worst value).
  `resume-gen`: added an arg pre-scan (rotate loop strips `--fast` from `$@` in
  any position, preserving order/spaces) + a FAST-conditional model-flags block;
  `RESUME_GEN_CLAUDE_FLAGS` still overrides everything. Verified: default→opus/high,
  `--fast`→sonnet/medium (incl. with `--cover` and in any position), override
  wins. Docs synced (README table + "dialing down"; TECH_SPEC §6, which was
  stale — still claimed sonnet/medium was the default). Launcher-only change,
  no baked scripts/templates touched → no Docker rebuild. `pytest` 58 passed.
- **2026-07-28** — **Eval judge run on high-match JD** (`jd_highmatch.txt`,
  the Brand & BD Manager posting). Scored two locked-fact drafts in
  `output/eval-jd_highmatch-2026-07-28/` → `judge.md`. **Verdict: candidate_2**
  (16 vs 19). Decider: c2 keeps `win_engagement` ("100% growth in online
  engagement... 10K+ followers"), covering the JD's named digital-campaign duty
  with quantified proof; c1 drops it for `win_ceo`/`ot_access` (qualitative,
  partly redundant), leaving no digital-marketing evidence. This is follow-up
  (b) from What's-next #1 — the fair `--judge` eval on a high-match JD.
- **2026-07-28** — **Tailored run: Brand & Business Development Manager,
  Consumer Health (high-match JD `jd_highmatch.txt`).** Profile `bd` (blending
  `dm` variants for the brand/DTC/retention bullets). Output
  `output/consumerhealthco-brand-bd-manager-2026-07-28-opus-4-8-high/` → **1 page**
  (exit 0, lines_free 1 / slack 19.7pt — tight). First render overflowed 2 pages
  / ~12 lines; in one edit dropped the `server` additional role, `win_portfolio`,
  `lg_xfn_kpi`, `ot_access`, and trimmed `thaifest` to 1 bullet → 1 page. Final:
  thaifest×1, winnergy×3 (b2c/engagement/retention), lgchem×2, otsuka×1, boots×1;
  highlights engagement/retention/skus. Coverage 52% (13/25); selection_gap
  (supply chain, launching/end-to-end product, commercial performance) left
  uncovered — already conceptually covered by lg_sourcing/ot_launch and no
  room/no better verbatim swap. `profile.suggested` pm 62 vs bd 58 (4-pt gap,
  kept bd — JD core is brand/BD/DTC). Draft only; not submitted.
- **2026-07-28** — **Tailored run: Metrolinx, Project Coordinator, Rail
  Corridor Extensions (Kitchener Corridor, GO Expansion).** Profile `pm`
  (`profile.suggested` agrees, pm 52 highest of 40/52/42/47). Output
  `output/metrolinx-project-coordinator-2026-07-28/` → **1 page** (exit 0,
  lines_free 1 / slack 19.2pt — tight). First render overflowed by 7 lines;
  cut `win_team`+`win_ceo`, `lg_stakeholders`, `ot_access` in one edit → still
  3 lines over; cut `win_portfolio` in a second edit → 1 page. Final: 5 roles /
  7 bullets — thaifest(1: tf_partnerships), winnergy(1: win_b2c), lgchem(2:
  lg_sourcing, lg_xfn_kpi), otsuka(2: ot_launch, ot_regulatory), boots(1:
  boots_frontline); highlights hl_experience + hl_gpa; no projects section
  (dropped for space, JD doesn't reward tooling/systems work). `yorkta` (FinTech
  TA) omitted — no relevance to a civil/rail JD. Coverage 20% (5/25);
  `selection_gap` was generic noise ("during", "go expansion") not worth
  chasing with only 1 line free; `content_gap` is Metrolinx/rail-specific
  vocabulary (railway corridor, civil engineering, construction) the bank has
  nothing on — left uncovered per the truthfulness guard. Cover letter
  (`cover_letter.yaml`) rendered 1 page on the first attempt — mirrors
  Metrolinx's public-sector/mission register (equity, "serving with passion,
  thinking forward, playing as a team"), leans on `ot_launch` (scope/schedule/
  budget, on-time, full regulatory compliance) and `lg_sourcing`/`lg_xfn_kpi`
  (contract negotiation, cross-functional coordination, KPI reporting) as
  proof, and the current `thaifest` role (multi-stakeholder partnership
  coordination, Toronto-based) for culture fit. Both PDFs are drafts pending
  human review.
- **2026-07-28** — **First live eval run (Phase 5), 3 configs on `jd.txt`.**
  Ran the harness twice (2-arm limit) with opus/high as the shared anchor:
  sonnet/medium vs opus/high, then opus/medium vs opus/high. All four runs
  selected the identical resume (7/25 bullets, 5/7 roles, 12% coverage 3/25,
  22 content gaps, 1 page, pm profile) — so model/effort changed only cost &
  speed here, not content. Cost: sonnet/medium $1.38, opus/medium $3.32,
  opus/high $3.70–3.73. Wall: 4m17s / 4m42s / 5m34s–5m59s. Tokens all ~2M
  (turn-count/context-reread dominated, not model). Takeaways: sonnet/medium
  = 63% cheaper + 35% faster for identical output; opus/medium = worst value
  (kill it); the real lever on this JD is the 22 content gaps, not the model
  (see [[raise-coverage-by-enriching-master]]). Caveat: single low-coverage JD,
  no `--judge`. Reports under `output/eval-run{1,2}-*-2026-07-28/`. Handoff
  "What's next" updated with the default-flip decision (awaiting user).
- **2026-07-28** — **Tailored run (opus-4-8-high): CSA Group, Project
  Manager – Health Care & Well-being (12-mo contract, bilingual EN/FR).** Profile
  `pm` (`profile.suggested` agrees, pm 59 highest). Output
  `output/csa-group-project-manager-2026-07-28-opus-4-8-high/` → 1 page (exit 0,
  lines_free 2 / slack 27pt). First render overflowed by ~13 lines; one big §6
  edit dropped `server` (additional role), the `highlights` block, `win_ceo`,
  `lg_sourcing`, `ot_regulatory`, and trimmed `thaifest` to its single strongest
  bullet → 1 page, 4 lines free. With real room and `selection_gap` empty, added
  `ot_regulatory` back (verbatim) since it directly hits this JD's core
  ("standards development", "health & safety standards", compliance) → still
  1 page, 2 lines free. Final: 5 roles / 7 bullets — thaifest(1: tf_infrastructure),
  winnergy(2: win_b2c, win_portfolio), lgchem(1: lg_xfn_kpi), otsuka(2: ot_launch,
  ot_regulatory), boots(1); no highlights. Coverage reads 12% but that's the
  bilingual-JD artifact again (content_gap = French stopwords); selection_gap
  empty, no term-swap. Resume-only (no cover letter requested). Draft only, not
  submitted. Note: distinct from the earlier `csagroup-…` (no hyphen) opus-4-8
  medium/high + sonnet-5 runs for this same posting.
- **2026-07-28** — Tailored-application run for the Toronto Transit
  Commission's "Operational Planner" posting (Operational Safety and Planning
  dept.) at `output/ttc-operational-planner-2026-07-28/`. Profile `pm` (JD is
  construction-project scheduling/rehab coordination — no direct domain overlap
  in `master.yaml`, but scope/schedule/budget + regulatory-compliance + MS
  Project/scheduling-software language transfers cleanly; `profile.suggested`
  agreed, pm 67 highest). `thaifest` trimmed to its single strongest bullet
  (`tf_partnerships`, per §3b "JD unrelated" branch) since this JD is
  ops/construction, not marketing/PR — chose the stakeholder-coordination
  variant over `tf_infrastructure` as more transferable. `yorkta` skipped
  (FinTech-only, no relevance). First render overflowed by 12 lines — in one
  edit dropped `server` (additional role, first per §6), then the
  lowest-priority bullet from each multi-bullet role (`ot_access`, `win_ceo`,
  `lg_stakeholders`) plus the `highlights` block (low-cost trim, §6 step 3) →
  1 page, exit 0, 3 lines free. Final: 5 roles / 7 bullets — otsuka(2:
  ot_launch, ot_regulatory), winnergy(2: win_b2c, win_portfolio), lgchem(1:
  lg_xfn_kpi), boots(1), thaifest(1); no highlights selected in the final cut.
  Coverage 12%/thin — `content_gap` is almost entirely TTC-specific/hiring-
  process boilerplate the bank has nothing on; `selection_gap` terms ("ai
  tool", "processes", "service") were generic/low-value or ironic to chase
  (the JD explicitly **prohibits AI-tool use in application materials** — see
  flag below) — no swap made. Cover letter (pm-grounded, mirrors TTC's
  public-sector/measured/mission-driven "Moving Toronto, Connecting
  Communities" register) rendered 1 page on the first attempt. Both
  `resume.pdf` and `cover_letter.pdf` draft-ready; not submitted anywhere.
  **Flagged to user in the report:** this specific JD's fine print bars use of
  any AI tool to generate submitted materials/responses and could disqualify
  an application that uses them — the human should weigh this carefully
  before using this draft as a starting point, independent of the repo's
  standing "draft for human review" rule.
- **2026-07-28** — **Tailored run (medium): CSA Group, Project Manager – Health
  Care & Well-being.** Profile `pm`. Output
  `output/csagroup-project-manager-2026-07-28-opus-4-8-medium/` → 1 page (exit 0,
  lines_free 0 / slack 9.5pt). First render overflowed 2 pages (~7 lines over);
  one §6 pass (dropped `server` additional role + `lg_stakeholders` +
  `win_portfolio`… then restored `win_portfolio` to keep hl_skus reinforced,
  cut `lg_stakeholders`+`server`) landed it. Final: 5 roles / 7 bullets —
  thaifest(1), winnergy(2: win_b2c, win_portfolio), lgchem(1: lg_xfn_kpi),
  otsuka(2: ot_launch, ot_regulatory), boots(1); highlights hl_experience +
  hl_gpa + hl_skus. Coverage 12% is the bilingual-JD artifact again
  (content_gap = French stopwords); selection_gap empty, no swap. Draft only.
  Mirrors the earlier opus-4-8-high run closely (that one used 2 highlights, no
  hl_skus/win_portfolio); sonnet-5-medium run also exists for this posting.
- **2026-07-28** — **Tailored run: CSA Group, Project Manager – Health Care &
  Well-being (12-mo contract, bilingual EN/FR posting).** Profile `pm`. Output
  `output/csagroup-project-manager-2026-07-28-opus-4-8-high/` → 1 page (exit 0,
  slack 9.5pt). First render overflowed 2 pages (~12 lines over); one §6 cut
  pass (dropped `server` additional role, then `win_ceo`, `tf_infrastructure`,
  `lg_sourcing`) landed it. Final: 5 roles / 7 bullets — thaifest(1),
  winnergy(2), lgchem(1), otsuka(2), boots(1); highlights hl_experience +
  hl_gpa. Coverage reads 12% but that's a bilingual-JD artifact (content_gap is
  mostly French stopwords); `selection_gap` empty, no worthwhile swap. Draft
  only. Note: a prior sonnet-5-medium run for the same posting already exists
  (`csagroup-projectmanager-2026-07-28-sonnet-5-medium`).
- **2026-07-28 (night, later)** — **Built Phase 8 — repo is now portfolio-
  publishable without PII.** (1) `RESUME_GEN_MASTER` env indirection: default
  still `./master.yaml`, threaded through `scripts/generate_resume.py` +
  `scripts/gap_digest.py` (env-aware `--master` default) and `resume-gen`
  (launcher `MASTER` var used in the agent prompt + Docker `-e` passthrough).
  (2) `master.example.yaml`: fictional "Robin Ellery Santos", 4 roles (1
  `additional:true`), all 4 profiles, per-bullet variants+themes, summaries,
  highlights, skills, projects. (3) `docs/sample/`: hand-tailored pm-profile
  `instance.yaml` + fixture `job_description.txt`, rendered to `resume.pdf`/
  `.docx` + `coverage.md` (exit 0, 1 page, 14 lines free, 68% coverage). (4)
  `tests/test_example_master.py` (4 tests: shape, no-real-PII tripwire, sample
  validates, JD coherence) — full suite 58 passed. (5) README: repo-layout +
  privacy note rewritten to the example-persona reality + a copy-paste "Try it
  without any setup" block. Real `master.yaml` confirmed still git-ignored/
  untracked throughout. `TODO.md` Phase 8 checked off.
- **2026-07-28 (night)** — Tailored-application run for Metrolinx's "Junior
  Project Coordinator, Environmental Programs and Assessment (EPA)" posting
  (Toronto, public-sector transit agency) at
  `output/metrolinx-junior-project-coordinator-2026-07-28/`. No domain overlap
  in `master.yaml` (no environmental/civil-engineering content) — profile `pm`
  chosen as closest angle (scope/schedule/budget, regulatory compliance,
  contractor/vendor/stakeholder coordination all transfer conceptually; JD's
  own `profile.suggested` agreed, pm 52 highest). thaifest included at 2
  bullets per §3b ("stakeholder/vendor coordination" JD-relevant category);
  `yorkta` skipped (FinTech-only, no relevance). First render overflowed by 13
  lines — cut `server` (additional role, first per §6). Second render still 7
  over — cut `win_ceo`, `lg_sourcing`, `tf_infrastructure` (lowest-priority per
  role) in one edit. Third render 3 over — cut `ot_access`. Fourth render: 1
  page, exit 0, `lines_free: 0` (no slack). Coverage 16%/thin — `content_gap`
  is almost entirely environmental-domain vocabulary (`environmental
  assessments`, `mitigation`, `transit`, etc.) the bank genuinely has nothing
  on; the two `selection_gap` terms ("assessment", "project assessment") had
  no room to swap for anyway. Cover letter (pm-grounded, mirrors Metrolinx's
  public-sector/mission-driven "passion, forward thinking, playing as a team"
  register) rendered 1 page on the first attempt — dropped a claimed metric
  (20,000+ attendees) from the culture paragraph mid-draft because the bullet
  carrying it (`tf_outreach`) wasn't in the final `instance.yaml`, only
  `tf_partnerships` was — a reminder to double check every letter claim against
  the *final* (post-overflow-cut) instance, not just the master bank. Both
  `resume.pdf` and `cover_letter.pdf` draft-ready; not submitted anywhere.
- **2026-07-28 (evening, later)** — Tailored-application run for AstraZeneca's
  "Project Manager, GBS Project Services" posting (Mississauga, ON) at
  `output/astrazeneca-project-manager-2026-07-28/`, this time off the recovered
  **real** `master.yaml` (not the 07-24 reduced-bank run). Profile `pm` (JD is
  project/change-management + customer service in pharma; `profile.suggested`
  agrees, pm 53). First render overflowed by 12 lines; in one edit cut `server`
  (additional role, first per §6) plus the lowest-priority bullet of each
  multi-bullet role (`tf_partnerships`, `win_team`, `lg_stakeholders`,
  `ot_agile`) → 1 page, exit 0, 3 lines free. Swapped `lg_stakeholders` back
  (verbatim) to cover the customer-engagement/stakeholder `selection_gap` → still
  1 page, 1 line free. Final: 7 bullets across thaifest/winnergy/lgchem/otsuka/
  boots. Remaining gap terms generic ("services", "collaboration") / boilerplate
  `content_gap` — no further swap. Cover letter (pm-grounded, mirrors AZ's
  collaborative/communities-of-practice/patient-mission tone) rendered 1 page on
  the first attempt. Both `resume.pdf` and `cover_letter.pdf` draft-ready; not
  submitted anywhere.
- **2026-07-28 (evening)** — Tailored-application run for Attix Pharmaceuticals'
  "Sales Manager, Inside Sales" posting (`output/attix-pharmaceuticals-sales-manager-2026-07-28/`).
  Profile `bd` (JD is pharma-distribution sales-team leadership + revenue/pipeline
  targets — closest fit even though the automated `profile.suggested` reads `pm`,
  scores were flat: bd 46 / pm 51 / dm 50 / general 49, not a real disagreement).
  First render overflowed by 10 lines; cut `server` (additional role, first per
  §6), `win_ceo`, `lg_intelligence`, `ot_clinical`, `tf_infrastructure` in one
  edit → 1 page, exit 0, `lines_free: 0` (essentially no slack left). Coverage
  16%/thin — `content_gap` was almost entirely job-posting boilerplate (benefits,
  "bachelor's degree", company name) master.yaml has nothing on, and the one
  `selection_gap` term ("time") wasn't worth chasing per §6 guidance — no swap
  made. Cover letter (bd-grounded, mirrors Attix's results-driven/team-development
  tone) rendered 1 page on the first attempt. Both `resume.pdf` and
  `cover_letter.pdf` are draft-ready for human review; not submitted anywhere.
- **2026-07-28 (later)** — **Recovered the genuine original `master.yaml` from
  Claude Code session transcripts.** User asked to look through old
  conversations where they'd built the master. Scanned all 81 `*.jsonl`
  transcripts under `~/.claude/projects/-home-joopjip-resume-generator/`,
  extracted every embedded master block, and scored each by how many of the 10
  past instances it validates + richness. Best = `b9187442-…jsonl` (2026-07-23):
  **7 roles** (adds `yorkta` + a full 8-bullet `winnergy` the mined version
  lacked), **25 bullets, 80 variants incl. full `dm` angle**, plus
  `authoring_rules`, `profiles` (bd/pm/dm/general), 4 `summaries`, 6
  `highlights` (incl. dm-only `hl_followers`/`hl_engagement`), 8 skill groups,
  `projects`, languages. Validates 8/10 past instances; the 2 that don't are the
  **07-24 runs, which were themselves generated from the lossy reconstructed
  bank (not the real master)** — so those instances are the off ones, master is
  authoritative. Adopted this as `master.yaml` (git-ignored, untracked),
  replacing the output-mined stopgap below. This is a strict superset of it.
  Not truncated (parses fully, all 12 sections complete). **Nothing invented —
  every byte is the user's own prior content.** Next: re-run the AstraZeneca
  tailor (Docker up now; render stage needs it).
- **2026-07-28** — Output-mined stopgap reconstruction of `master.yaml` (later
  superseded by the transcript recovery above). Merged the partial
  `output/general-resume-2026-07-24/_content_bank.yaml` with real bullets from
  all 10 past `output/*/instance.yaml` runs, verbatim. Gave 6 roles / 17
  bullets / 33 variants, no `dm`. Kept in history as the fallback method if
  transcripts are ever unavailable.
- **2026-07-28** — Re-themed the web UI (`web/templates/index.html`) from the
  sage-green "matches the tracker" palette to a pastel-pink **"Blush Rosé"**
  theme, so the resume generator reads as visually distinct from the
  Fieldnotes tracker (:8000, still sage). Renamed the CSS `--sage*` tokens to
  `--pink*` (primary `#C4657F`, strong `#A24862`, tint `#F8E2EA`), retinted the
  neutrals to warm blush, updated the favicon fill + header comment. Scope was
  **web UI only** by the user's choice — the resume/cover-letter PDF+DOCX
  accent stays maroon `#7A2E2E`, so **no Docker rebuild** was needed. App
  serves the template from disk per-request, so the change is live on reload.
- **2026-07-25** — Full-repo health/effectiveness review (no code changes).
  Tests green (31 passed, 23 skipped). No bugs found in validate/coverage/
  render/launcher — code is clean and well-commented. Confirmed two standing
  gaps, both = Phase 8: (a) `master.yaml` still absent from this checkout, so
  tailoring can't run normally; (b) 23/54 tests skip for lack of a checked-in
  master, so the core guardrails (validate.py, coverage.py) get **no real-data
  assertions in CI** — a `master.example.yaml` fixture fixes both the CI gap
  and portfolio-publishability at once. Also: eval harness still never run
  live, so AI-selection quality remains unmeasured. Recommended next step:
  Phase 8 `master.example.yaml`.
- **2026-07-24** — Tailored a resume + cover letter for AstraZeneca's
  "Project Manager, GBS Project Services" posting (Mississauga, ON) at
  `output/astrazeneca-projectmanager-2026-07-24/`. Real `master.yaml` is
  **still absent** from this checkout (see below), so this run reused the
  same reduced, verbatim-only content bank a prior session reconstructed at
  `output/general-resume-2026-07-24/_content_bank.yaml` (via
  `--master` override on `render`; `cover` doesn't take `--master`, it reads
  the letterhead from `instance.yaml` directly). Profile: `pm`. Resume hit
  2-page overflow on first render (~3 lines over) — cut `win_portfolio`
  (Winnergy) per §6, re-rendered to 1 page (exit 0, coverage 36%, no
  worthwhile selection-gap swap available given the thin bank). Cover letter
  rendered 1 page on first attempt (exit 0). **Open:** real `master.yaml`
  still missing — every tailored run until it's restored is working off the
  reduced bank (single `default` bullet variant only, no `bd`/`pm`/`dm`
  angles, no `server`/`projects`), so coverage and bullet selection are
  weaker than the pipeline is designed for. Restoring it is the top blocker
  for normal operation.
- **2026-07-24** — User asked for a general (un-tailored) resume. Discovered
  `master.yaml` is **absent from this checkout** (pipeline can't render without
  it). Reconstructed a small content bank from real data in past
  `output/*/instance.yaml` runs (verbatim, nothing invented) at
  `output/general-resume-2026-07-24/_content_bank.yaml`, wrote a `general`-profile
  `instance.yaml`, and rendered one-page PDF+DOCX via
  `resume-gen render --instance … --master …`. Dropped the part-time Boots role
  to fit one page. **Open:** real `master.yaml` still missing — restore it to
  get the normal tailoring pipeline working again.
- **2026-07-24** — User asked to create `CLAUDE.md` + this handoff; both already
  existed and satisfy the ask, so nothing was recreated. Re-verified the
  `master.yaml` remediation holds (untracked, absent from history bar the
  synthetic test fixture, `.gitignore` anchored). Repo visibility still
  **UNVERIFIED** — `gh` not authed here; user must confirm/set the repo private.
- **2026-07-24** — Created `CLAUDE.md` and this handoff file per user request,
  to give future agents a fast pickup path. No code changes.
- **2026-07-24** — Resolved public exposure of real `master.yaml` (see
  "What's done" above for full detail). Local `main` and `origin/main` both
  at `5fc2c0a`.
- **2026-07-24** — Local commit `640ef1f` → rebased as `5fc2c0a`: anchored
  `.gitignore`'s `master.yaml` rule to repo root, added synthetic
  `tests/fixtures/gap_runs/master.yaml` fixture the gap-digest tests need.
- **2026-07-24** — `46a65cb` (pre-rewrite): added `resume-gen gaps` command
  (Phase 6) and fixed a backtick command-substitution bug in the tailor
  prompt's TASK heredoc.
- **2026-07-23** — Added York University FinTech TA role; pinned Thai
  Festival role as an always-include anchor after a pharma-JD run dropped it.
- **2026-07-22** — Added the Thai Festival Toronto PR internship to
  `master.yaml`.
- **2026-07-20** — Phase 7 (application tracker) marked skipped — already
  exists as a separate service.
- **2026-07-19** — Phase 5 (eval harness) and Phase 6 (gap digest) built;
  CI added; stemmer bug fixed.
