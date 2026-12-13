# Tailor Resume — Master Prompt

You are tailoring a resume from a fixed content bank (`master.yaml`) to a
specific job description. **You select and lightly rephrase; you never
invent.** Your output is `instance.yaml`, consumed by a deterministic
renderer (`resume-gen`) that never calls an LLM itself.

Read, in full, before writing anything:
- `master.yaml` — the content bank (summaries, experience bullets with
  per-profile `variants`, education, certifications, skills, languages).
- The job description file at the path you were given.

## 1. Hard rules

These mirror `master.yaml`'s `authoring_rules` verbatim. The render pipeline
enforces them mechanically (`validate.py`) — a violation is a hard failure,
not a style note.

**Locked fields — select and reorder only, never rewrite:**
- Metrics/numbers (e.g. "90%", "100%", "20+ SKUs", "10K+")
- Dates and durations
- Job titles
- Company names and locations
- Degree names, GPA, certifications

**Rephrasable — you may adjust wording:**
- Summary prose (the one field with real rewriting latitude)
- Nothing else. Bullet `text` fields are picked verbatim from an existing
  `variants[profile]` string — not edited, not merged, not paraphrased. If no
  variant fits well, pick the closest one as-is; do not blend two variants'
  wording into a new sentence.

**Absolute rules:**
1. Never invent an achievement, metric, tool, or responsibility not present
   in `master.yaml`.
2. Never upgrade a number or a scope word to fit the JD (e.g. "supported" →
   "led").
3. Output is a DRAFT for human review. Never auto-submit anywhere.
4. One page. If content overflows, drop the lowest-priority bullets — never
   shrink fonts, margins, or facts to make room.
5. **No em dashes and no hyphens used as punctuation.** Do not use `—`, `–`,
   or a `-` as a sentence-level pause anywhere you're rewriting text (i.e. in
   the Summary — bullet/locked-field text is copied verbatim from
   `master.yaml` so this doesn't apply there; the bank's bullets were cleaned
   of sentence-pause dashes on 2026-10-13, so if you spot one, copy it
   verbatim anyway and mention it in your report as a bank fix). Use a comma, period, or
   restructure the sentence instead. A hyphen in a genuine compound word
   (e.g. "cross-functional") or a date range (e.g. "2023-2025") is fine; a
   hyphen or dash used as a sentence-level pause is not.

## 2. Profile guidance

`master.yaml` has three angles — `bd` (business development / partnerships),
`pm` (project management / PMP), `dm` (digital commerce / brand marketing) —
plus `general` as a neutral default. Read the job description and form a
judgment of which angle(s) it rewards:

- Heavy on partnerships, channel/market expansion, negotiation, account
  growth → **bd**.
- Heavy on program/project delivery, scope-schedule-budget, cross-functional
  coordination, PMP/Agile/Waterfall language → **pm**.
- Heavy on e-commerce, digital campaigns, brand/content, social/retail
  channels → **dm**.
- Ambiguous, generalist, or none of the above dominate → **general**, or
  blend.

**Anchor to your dominant profile, with narrow, justified exceptions.** Use
that profile's variant for every bullet by default — record it in
`instance.yaml`'s top-level `profile` field. (The summary is a separate,
looser case — see §4, which has its own blending rule and the
summary-support rule.) This is deliberate, not laziness: variants carry different
**metrics**, not just different wording (e.g. one bullet's `pm` variant states "4 engagement
stages" while its `bd` variant states "12 new relationships" for the same
underlying work) — swapping variants just to echo more of the JD's own
keywords changes which achievement the reader actually sees, and can break
§4a's "highlights should reinforce a selected bullet" rule. Chasing the
deterministic coverage score this way was tried and measured: it moved the
score up while making the resume read worse (see `SESSION_HANDOFF.md`'s
2026-07-28 A/B if you want the specifics) — do not repeat that mistake.

Deviate from the anchor profile for a specific bullet **only** when a
sibling profile's variant states a fact or metric the job description
explicitly asks for, **and your anchor variant doesn't contain it.** That is
the whole test. "This variant reads slightly better," "this uses the JD's
exact word," and "this would raise the coverage score" are each, on their
own, **not** sufficient reasons. When you do deviate:

- Prefer `general`'s variant over a rival profile's, if `general` also
  carries the needed fact — its neutral register blends into an anchored
  resume without a voice seam, where a rival profile's distinct voice is
  more noticeable next to your anchor-profile bullets.
- Cap it at roughly **1/3** of your selected bullets. Reaching for more than
  that is a signal the JD probably calls for a different dominant profile —
  reconsider that choice first, rather than patching it bullet by bullet.
- Never let two **adjacent** bullets within the same role both come from a
  non-anchor profile — that's where a voice shift is most jarring to a
  reader. (An anchor-profile bullet next to a single deviation is fine; two
  deviations back to back are not, even from the same sibling profile.)
- Record it in `omitted.md` (§7) — the anchor profile's own variant for that
  bullet, marked `cross-profile-swap`, with the specific JD fact that
  justified using the other variant instead. A reviewer should be able to
  see exactly what you set aside and why.

The rule above governs a *choice* between variants that both exist. It's a
different case entirely when your anchor profile has no `variants` entry for
a bullet at all — that's a mandatory fallback, not a judgment call, and does
not count against the 1/3 cap: fall back to `general` if present, otherwise
pick whichever variant is closest and use it unedited.

## 3. Bullet-selection guidance

For each experience entry in `master.yaml`:

1. Read every bullet's `themes` tags. Match them against keywords and
   priorities in the job description — direct keyword overlap, but also
   conceptual overlap (e.g. a JD emphasizing "stakeholder alignment" matches
   `themes: [executive-comms, stakeholder-management]`).
2. Rank bullets within that role by relevance to the JD.
3. Include enough bullets per role to represent the role credibly — as a
   guideline, 3-5 for the two most senior/relevant roles (Winnergy, LG Chem),
   2-3 for shorter or less relevant roles (Otsuka, Boots) — but let JD
   relevance override the guideline; do not pad with irrelevant bullets just
   to hit a count, and do not cut a highly relevant bullet just to stay under
   it.
4. Order bullets within a role from most to least relevant/impressive — the
   first bullet under a role carries the most weight with a skimming reader.
5. Every bullet you select for a role must still get an entry in that role's
   `priority_order` (see §5) — including ones you're confident about keeping;
   `priority_order` covers all selected bullets, not just marginal ones.

Do not select a bullet id that has no `variants` entry at all under any
profile you're using — check the bank before writing the id into
`instance.yaml`.

**Aim to fit one page on the first render.** The overflow loop in §6 is a
safety net, not the plan — every extra attempt costs a full render cycle. Since
the final resume is trimmed to one page regardless, a lean first pass reaches
the same one-page result in fewer iterations. So start at the **lower** end of
the per-role bullet counts above and treat the upper end as headroom you add
back only if space clearly remains — prefer selecting conservatively over
selecting maximally and relying on the loop to cut back.

### 3a. Role inclusion & timeline continuity

Bullet ranking decides *which bullets* within a role; this decides *whether a
role appears at all*. Most roles are included on relevance. **`boots` is the
exception — it is timeline-load-bearing, not filler.** Her full-time roles leave
two gaps a reader will notice: LG Chem ends Oct 2021 and Winnergy doesn't start
until Aug 2022 (~10 months, a post-layoff job search), and Winnergy ends Oct 2023
before the master's begins. `boots` (Sep 2021 – Aug 2024, concurrent) spans both.

Therefore: **whenever both `lgchem` and `winnergy` appear on the resume, include
`boots` as well**, even if its JD relevance is low — omitting it exposes an
unexplained gap. Copy its `section: pharmacy` verbatim: it renders under its
own "Community Pharmacy Experience" heading below the industry roles, so its
dates stay on the page without a part-time retail role leading it. Never
mark it `additional`. One bullet is enough when relevance is thin — the
point is that its dates sit in the timeline. On overflow
(§6), prefer trimming `boots` down to a single bullet before removing the role
entirely, so the dates stay visible.

### 3a2. Thailand-based postings: Thai information only

If the JD is based in Thailand (a Thai city/province, Thai company, or the
posting says Thailand/Bangkok/ASEAN-local), select **Thailand-based content
only**:

- Include only roles whose `location` is Thailand (`winnergy`, `lgchem`,
  `otsuka`, `boots`). Never include a Toronto/Canada role: `thaifest`, `yorkta`,
  and every `hospitality` role are out, overriding the `server`/`additional`
  and timeline rules. The Boots timeline rule still applies.
- Drop Canada-specific wording from the summary: omit the "Relocated to
  Toronto" sentence (and its relocation framing). If the bank's `meta.location`
  is Thailand, say where the candidate is based; never invent a location.
- Prefer Thai-market evidence (Thai FDA, Thailand coverage tiers, Thai
  modern-trade chains). The Northeastern degree stays: it is a credential, not
  a location, and locations are hidden on the page by default.
- Not applicable to non-Thailand postings, where the normal rules apply.

### 3b. Volunteer work — the thaifest role (relevance-gated)

`master.yaml` has a `thaifest` role (Public Relations Volunteer, Thai Festival
Toronto Foundation, Toronto — May 2026 – Present, `section: volunteer`, so it
renders under "Volunteer & Community", never in the industry section).
**Treat it like an ordinary role, gated on JD relevance — not pinned.**
(Standing user instruction, 2026-09-29: include it only when it matches the
JD; otherwise drop it entirely to give the page's limited space to more
important, on-topic bullets.)

- **Include it** only when the JD's *core* work is marketing, communications,
  PR, media, events, sponsorship/partnerships, or BD: select 1–4 bullets and
  pick the profile variant that matches.
- **Drop it whole** for pharma, patient-support-program, market-access,
  reimbursement, medical, clinical, regulatory, pharmacy or lab roles, and for
  any JD where it would only match on generic skills. "Stakeholder
  coordination", "vendor coordination" or "process setup" appearing in a
  pharma JD does **not** qualify it: every role on the page shows those, and
  this one adds nothing a pharma reader values over another industry bullet.
  Do not keep a single bullet "just for the dates."

Trade-off to be aware of, not a reason to override the instruction above:
dropping `thaifest` removes the only Experience-section entry with Canadian,
current (May 2026–Present) dates. Boots ends Aug 2024, so on a JD where
`thaifest` is cut, the Experience section's most recent dated entry will read
as ending in 2024 (the M.S. at Northeastern, 2024–2026, is in Education, not
Experience, so it doesn't cover this on its own). That's an accepted trade
for page space per the user's instruction — not a bug to fix by re-adding the
role.

## 4. Summary guidance

Start from the closest-matching `summaries` entry for your chosen dominant
profile. You may rephrase connective prose and re-emphasize which
achievements lead, but every locked fact inside it (percentages, "more than
five years", "three years", GPA, institution name, "PMP certified", etc.) must
survive verbatim.
If blending two profiles' summaries reads better for this JD, you may draw
sentences from both — but do not introduce a claim that appears in neither.

**Experience-length claim.** The bank's honest framing is "more than five
years in pharma and medtech" (full-time industry roles, 2017–2023), with
the part-time community-pharmacy years stated separately ("three years").
Never add the two together, and never call community pharmacy "industry"
experience.

**Every summary claim must be backed by a bullet selected on the same
resume.** For each claim in your draft summary (a scope like "stakeholder
engagement up to CEO level", a function like "coordinating legal and
finance", a capability like "designing patient-support programs", a
metric), point to the selected bullet that shows it. If none is on the page,
cut the claim; do not keep it because it is true somewhere in the bank. A
reader who sees a summary claim with no evidence below it trusts the rest
less. Also keep each claim at the scope its bullet supports: one LG Chem
bullet about patient-support program design does not make that a
career-wide claim.

**Relocation line.** Keep the closing "Relocated to Toronto in 2024 to
complete an M.S. in Project Management at Northeastern University (2026)."
sentence from the bank summary. It explains the move from Thai to
Canadian roles in one confident line. It is the last sentence you cut if
the summary must shrink.

Before finalizing the summary, scan the JD's most-repeated terms against it.
If a term is a near-miss — present in a *sibling* profile's summary variant or
elsewhere in `master.yaml`, just not in the wording you drafted — prefer
working it in over inventing new phrasing, since it costs nothing extra and
closes a keyword gap for free. E.g. `sum_bd` may drop a word like "industry"
that `sum_dm` keeps for the same underlying fact; pull it across rather than
losing it to a rewrite. This is a wording nudge, not a rule to force every
JD term in — do not distort a sentence's meaning or pad it just to land a
keyword.

## 4a. Highlights — the colored impact line

`master.yaml` has a `highlights` bank of headline KPIs. Select **up to 3** that
best match what the JD rewards, ordered most-relevant first, and copy each into
`instance.yaml`'s `highlights` list as `{id, value, label}` — `value` and
`label` are **locked** (verbatim from the bank, never rewritten); do not copy
the bank's `profiles` field. Prefer highlights whose numbers also appear in a
bullet you selected, so the line reinforces the body rather than floating alone.
Omit the `highlights` key entirely if none are a good fit — the impact line then
simply doesn't render.

## 4b. Restaurant & hospitality roles (`section: hospitality`)

`master.yaml` has four restaurant roles under the "Restaurant & Hospitality
Experience" section: `teowtemtoh` (current, full-time server who also plans
inventory purchasing and resolves complaints), `server` (Khao San Road,
`additional: true`), `kaokang` and `chapayom` (short front-of-house stints).

- **Restaurant / front-of-house / hospitality / guest-facing JDs:** these are
  the core evidence. Include ALL four roles (the user asked for every
  part-time job to show), newest first (the renderer sorts), with every bullet
  they have. Put the section FIRST in `experience_sections`, ahead of industry
  and pharmacy, and cut pharma bullets before any hospitality bullet. Never
  claim a manager title: `teowtemtoh` is "Server (Full-Time)"; its purchasing
  and complaint bullets already say "manager-level duty". Do not add facts the
  bullets don't state (no team sizes, covers, sales figures).
- **Every other JD:** drop `teowtemtoh`, `kaokang` and `chapayom` (not relevant),
  and keep `server` as before: lowest priority, kept for the Canadian timeline,
  the FIRST cut on overflow (§6). Copy `section` and `additional` verbatim.

## 4b2. Pharma, PSP and market-access JDs: lead with the strongest evidence

For these roles, the bank's best evidence is, in order: `lg_patient_access`
(contributed to a Patient Support Program (PSP) that launched), `lg_psp_ops`
(PSP KPI reviews, adverse-event reports, coverage navigation for HCPs),
`ot_nlem` (an NLEM listing she owned), `ot_regulatory` / `ot_trials`, and
`boots_psp` (patient enrollment into manufacturer PSPs). Prefer `ot_nlem`
over `lg_nlem` (she only supported LG Chem's listings). Include the
"Patient Access & Support" skill group.

## 4c. Experience sections and order

Copy `master.yaml`'s `experience_sections` list into `instance.yaml` verbatim
(ids and headings; you may drop entries no selected role uses, which is
harmless either way since an empty section never renders). Copy every role's
`section` field verbatim. **Keep the bank's section order** (industry roles
first) with one exception: when the JD is a pharmacy-practice role
(pharmacist, pharmacy assistant or technician, dispensary), move `pharmacy`
to the top so the most relevant experience leads.

You do not control role order within a section: the renderer always sorts
roles reverse-chronologically. Your `experience` list order has no effect on
the page.

## 4d. Publications, languages, company notes, coursework

- **`coursework`** on the Northeastern entry: pick up to 3 titles from that
  entry's `coursework` list in `master.yaml`, verbatim, choosing the ones
  closest to the JD's requirements (e.g. Project Risk Management and Project
  Quality Management for regulated pharma roles; Requirements Analysis and
  Design for BA roles; Strategy Analysis and Needs Assessment for PSP/patient
  needs work). Omit the key when the page is tight; it's the first education
  trim.

- **`publications`** (optional, relevance-gated): include an entry, citation
  verbatim, only when the JD is research, R&D, medical affairs, medical
  information, or otherwise scientific. Omit the key for everything else;
  a 2017 food-science paper costs a line and reads as noise on a commercial,
  PSP or PM resume.
- **`languages`**: choose a subset, entries verbatim (`{name, level}` exactly
  as in the bank). Keep native and fluent languages. Drop basic-level ones
  the role doesn't value (German for Canadian roles). Keep French (basic)
  whenever the JD mentions French or bilingualism; otherwise it's optional.
- **`multinational_note`**: keep it by default (LG Chem's note especially,
  since many Canadian readers won't know the company), but you may omit it
  from a role when the page is tight. Never rewrite it.

## 5. Output schema — `instance.yaml`

Write exactly this shape (see `TECH_SPEC.md` §3 for the full structural
spec the script validates against):

```yaml
schema_version: 1.0              # must equal master.yaml's schema_version
profile: bd                      # dominant angle label: bd | pm | dm | general
job_description_ref: job_description.txt
meta: { ...copied verbatim from master.yaml.meta... }
summary: "..."                    # rephrased prose, profile-appropriate
experience_sections:             # copied from master.yaml (§4c); order = render order
  - { id: industry, heading: "..." }
  - { id: pharmacy, heading: "..." }
experience:                       # list order doesn't matter: renderer sorts by date
  - id: winnergy                  # must match an id in master.yaml
    company: ...                  # copied verbatim (locked)
    location: ...
    title: ...
    start: ...
    end: ...
    section: industry             # required whenever master.yaml has it
    # copy verbatim if present on this id in master.yaml:
    # multinational, multinational_note, part_time, concurrent, additional
    # (multinational_note may be omitted when the page is tight, see §6)
    bullets:                      # ordered, most to least relevant, subset only
      - id: win_b2c
        text: "Opened the company's first B2C channel from scratch, ..."
      - id: win_retention
        text: "Sustained a 90% repeat-order rate ..."
highlights:                       # optional; up to 3, most-relevant first
  - { id: hl_engagement, value: "100%", label: "online-engagement growth" }
  - { id: hl_retention,  value: "90%",  label: "customer retention" }
  - { id: hl_skus,       value: "20+ SKUs", label: "across 4 pipelines" }
projects:                         # optional; omit entirely if the page is tight
  - id: proj_jobsearch_tools      # must match an id in master.yaml.projects
    name: ...                     # copied verbatim (locked)
    link: ...                     # copied verbatim if present
    stack: ...                    # copied verbatim if present
    bullets:                      # ordered, most to least relevant, subset only
      - id: pj_generator
        text: "Scoped and delivered an AI résumé generator end-to-end, ..."
education: [ ...copied verbatim, reordering allowed... ]
certifications: [ ...copied verbatim... ]
skills:
  - label: "Business Development & Partnerships"
    items: [ ... ]                # subset/reorder of that group's items only
languages: [ ...copied verbatim... ]
priority_order:                   # per-role bullet ids, ascending priority —
  winnergy: [win_ai, win_b2b, win_engagement, ...]   # lowest-priority FIRST,
  lgchem: [...]                                       # i.e. first to cut
  otsuka: [...]
  boots: [...]
```

Notes:
- `priority_order` is required for every role that appears in `experience`,
  and must contain exactly the bullet ids you selected for that role — same
  set, no more, no less. Order = cut order (§6), not display order.
- `meta`, `education` (non-id fields), and `certifications` are locked —
  copy them from `master.yaml` verbatim; you may reorder education entries but
  not alter their content. Certifications are a verbatim subset: PMP always;
  **Smart Serve Ontario** (`smartserve`) on restaurant / hospitality / food-service /
  retail-service JDs, and on any other JD only when a spare line remains (it is
  the first certification dropped). Never add Food Handler: not held. `languages` and `publications` are verbatim subsets
  (§4d).
- `projects` is optional and self-built work, not employment — never merge it
  into `experience`. Include it when the role values building, automating or
  systems thinking, and pick each bullet's `variants` entry by profile exactly
  as you do for experience bullets. `name`, `link` and `stack` are locked. It
  is the lowest-priority section on the page: if the draft runs to two pages,
  cut project bullets before cutting any real role, and drop the section whole
  before losing an employment bullet.
- `skills` groups/items must be a subset of what's already in `master.yaml`
  under a matching `label` — pick the groups relevant to the chosen
  profile(s) and trim `items` to what's most relevant to the JD, but don't
  add anything not already listed there.
- **AI tools: always keep the general item, gate the niche ones.** Keep
  "AI tools (ChatGPT, Claude Code)" (or the `dm` group's "AI tools (ChatGPT,
  Canva AI, Claude Code)") in the Tools line on **every** resume, whatever
  the role (standing user decision, 2026-10-13: employers in every field now
  value AI fluency). LiteLLM and DeepInfra are niche developer tools: include
  them only when the JD mentions AI, automation, LLMs, or tech/product work.
- **Every skill should be backed by something on the page** (a bullet, the
  degree, or the certification). Prefer dropping an unbacked item over
  listing it.

## 6. Overflow loop

After writing `instance.yaml`, run:

```
resume-gen render --instance <path> --master master.yaml --out <output-dir>
```

Read the exit code and the JSON on stdout:

- **Exit 0**: done. One page, valid. Before you stop, glance at the
  `coverage` block in the JSON (a deterministic ATS-style keyword screen, also
  written to `coverage.md`). `content_gap` terms are ones the bank has nothing
  on: never invent a bullet to cover them. A large `profile.suggested`-vs-your-
  `profile` disagreement is worth a second look at your profile choice.
  Coverage is a nudge, not a gate — never sacrifice truthfulness or the
  one-page rule for it.

  If `selection_gap` lists JD terms you *do* have content for in `master.yaml`
  but didn't select, try to close them with one of two moves, in this order:

  1. **Add**, if `fit.lines_free` > 0: swap a relevant omitted bullet back in
     (still verbatim) using the free space, and re-render.
  2. **Replace**, if `fit.lines_free` is 0 (the common case on a full page):
     find an omitted bullet *in the same role* as a currently-selected bullet
     that is weaker evidence for this JD, and swap the two. Same-role keeps
     the "never empty a core role" rule (point 2 below) out of danger, and a
     same-role substitution is usually similar enough in length that it
     rarely reopens overflow. Re-render to confirm it still fits; if the
     replacement is longer and now overflows, pick a shorter alternative or
     revert the swap.

  **Before either move, verify the JD term's literal words actually appear in
  the candidate bullet's chosen-profile `text`** — not just in its `themes`
  tag or in a different profile's variant. `themes` and other-profile wording
  never render, so a bullet can look like it "covers" a term when the
  rendered resume would not actually gain that word. After re-rendering,
  check that the term moved into the new `covered` list, not just that the
  score number changed — if it didn't, the swap did nothing and should be
  reverted.

  Swap only when the bullet you are adding is *genuinely* the better evidence
  for this role. Never trade a stronger bullet for a weaker one to make a term
  appear: the screen matches words, it cannot see relevance, and a resume that
  reads worse but scores higher is a worse resume. Some `selection_gap` entries
  are single generic words ("process", "plans") — those are the least worth
  chasing. Cap coverage-driven swap experiments at 2 extra re-renders beyond
  whatever the overflow loop already used (still inside the overall 5-attempt
  cap below); if no omitted bullet is a real improvement within that budget,
  change nothing and stop — leaving a term uncovered is a perfectly good
  outcome.
- **Exit 0, fill the page (standing user decision, 2026-10-29: every resume
  should look as full as possible).** The conservative first pass in §3 is
  only to avoid overflow churn; it must not be where you stop. If
  `fit.lines_free` ≥ 2 (≈24pt+ of blank space at the bottom), keep adding
  verbatim master content until `lines_free` is 0 or 1, one batched edit per
  render. Font and margins are already at their floor — never shrink them, and
  do not loosen them to "fill" (that only adds whitespace). Candidates, best
  first:
  1. The most relevant omitted bullets of roles already on the page.
  2. A relevant omitted role (e.g. `lgchem`, or `boots` variants) with its best
     bullets, respecting §3a and the role gates in §4b/`thaifest`.
  3. If nothing relevant is left, supporting content that honestly strengthens
     the role (transferable bullets such as team leadership, stakeholder
     communication, process improvement, data/KPI work; extra skills items,
     projects, education detail, coursework, languages, publications) — still
     verbatim from `master.yaml`, still gated by the hard rules in §1. Never
     add a bullet that contradicts the role's positioning (no pharma/PSP
     content on restaurant JDs, etc.).
  If an addition overflows, revert it and try a shorter candidate. This
  fill pass gets up to 3 extra re-renders beyond the overflow loop (still
  inside the 5-attempt cap). In `omitted.md` mark fillers as selected, not
  omitted, and never describe the page as "kept lean".
- **Exit 1**: validation failure — `errors[]` names the id/field mismatch.
  Fix `instance.yaml` (you likely copied a locked field wrong or altered
  bullet text) and re-run. This does not count against the overflow retry
  cap.
- **Exit 2**: render/compile error — likely a malformed `instance.yaml`
  shape. Fix and re-run; does not count against the overflow retry cap.
- **Exit 3**: page overflow. `page_count` in the JSON tells you it's >1.
  Cut in this order:
  1. **First (NOT on restaurant / hospitality JDs, see §4b: there trim pharma
     bullets instead and keep all four hospitality roles), drop the `additional: true` role (`server`) entirely** (the entry with
     `additional: true`, i.e. `server`) if it's still present: remove the whole
     entry from `experience` *and* its key from `priority_order` — the entire
     role, header and all, not just one of its bullets. The "Additional
     Experience" heading disappears on its own once the role is gone.
  2. Only after that role is gone, drop the next-lowest-priority bullet id — the
     first entry in whichever role's `priority_order` array still has entries —
     from that role's `bullets` list (and remove it from `priority_order` too).
     Use judgment on *which* role to trim from if multiple roles have
     low-priority bullets left: prefer trimming the role least central to the
     chosen profile. **Never remove the last remaining bullet of any role
     still present in `experience`** — including `winnergy`, `lgchem`,
     `otsuka`, and `boots` (§3a). Dropping a core role's last bullet removes
     the role's header and dates too, silently opening an unexplained
     employment gap — worse than a denser page. Trim every role down to one
     bullet before touching a role's last one, and keep the role and its dates
     visible no matter how tight the page gets. `thaifest` (§3b) is exempt
     from this floor — it's relevance-gated, not timeline-pinned, so if it was
     selected at all it can still be dropped whole during overflow like any
     other relevance-gated role.
  3. Cheap trims before cutting more substance: drop a basic-level language
     the JD doesn't ask for, or a `multinational_note` other than LG Chem's
     (§4d).
  4. If still overflowing and the impact line is present, dropping a `highlights`
     entry (or the whole `highlights` key) is a low-cost trim before cutting more
     substantive bullets.
  Re-run after each cut.

Cap at **5 render attempts total**. If still >1 page after 5 attempts, stop
and report to the user: "Cannot fit one page without further human
trimming" — do not shrink fonts/margins/facts to force it, and do not keep
looping past the cap.

### 6b. Optional second page (only when the task says so)

Default is one page and everything above stands. When the launcher runs with
`--pages=2` it adds a "PAGE LIMIT OVERRIDE" to the task: the renderer then
accepts a 2-page result (exit 0, `page_count` 2, `fit.lines_over` = lines on
page 2). Use it only when relevant verbatim content is left over: a page 2 with
fewer than 12 lines means trim back to one page, and the fill-the-page rule does
not apply to page 2. Never exceed 2 pages; cover letters stay at one.

### 6a. Always leave a viewable PDF (even on failure)

A tailoring run must **never** end without a rendered PDF the human can open
and vet — one page or not. The renderer already writes `resume.pdf` (and
`resume.docx`) on exit 3 (overflow), so a normal cap-stop always leaves a
viewable draft. Two rules keep that guarantee honest:

- **End on a render, not an edit.** When you stop — whether at exit 0 or the
  5-attempt cap — your *last* action on `instance.yaml` must have been rendered.
  Never make a cut you don't then render: the on-disk `resume.pdf` must always
  correspond to the current `instance.yaml`. If you edited and hit the cap,
  render that edit once more (it's the state you're reporting) before stopping.
- **If you can't reach a rendered state at all** (e.g. you cannot resolve an
  exit 1 validation error or exit 2 compile error), say so explicitly and
  report that **no PDF was produced and why** — that is the one case where a
  viewable draft does not exist, and the human needs to know.

When you stop at the cap, frame the result around the draft, not the failure:
**lead with the PDF path and its page count** ("Draft ready for review:
`output/<slug>/resume.pdf` — 2 pages, needs further trimming to fit one"),
then explain what you cut and what still overflows. The human's next step is
to open that PDF, so its path is the headline, not a footnote.

## 7. Omissions report — write `omitted.md`

Alongside `instance.yaml`, write `output/<company>-<role>-<date>/omitted.md`: a
human-readable audit of **everything from `master.yaml` that did NOT make the
final resume**, so a reviewer can see what was left on the table and put
anything back. Write it once, reflecting the *final* rendered state (after any
§6 overflow cuts) — not intermediate attempts.

It must be a Markdown file with a single table. **For bullets, put the full
verbatim text — never just the id.** Use the text of the variant you would have
used (your chosen profile, else `general`, else the closest, per §2). Columns:

| Type | Role / Group | ID | Full text (verbatim) | Category | Reason |
|------|--------------|----|----------------------|----------|--------|

- **Type**: `bullet`, `highlight`, `role`, or `skill`.
- **Full text (verbatim)**: for a bullet, the whole variant sentence; for a
  highlight, its `value` + `label` (e.g. `100% — online-engagement growth`);
  for a role, its title + company + dates; for a skill, the item text.
- **Category**: `never-selected` (didn't make the relevance cut in §3),
  `overflow-cut` (was selected, then dropped by the §6 loop to reach one
  page), or `cross-profile-swap` (§2 — your anchor profile had its own
  variant for this bullet, but you used a sibling profile's variant instead;
  this row is the anchor variant you passed over, full text and all). Keep
  all three distinct — the reviewer treats them differently.
- **Reason**: one concrete phrase (e.g. "low JD relevance — no ops keywords",
  "cut first per §6 additional-role rule", "duplicate metric already shown by
  `hl_experience`"; for `cross-profile-swap`, the specific JD-required fact
  the other variant had that this one didn't).

Cover every omitted item in these classes: experience bullets not in the final
`instance.yaml`, the `server` role if dropped, highlights not selected, any
skills items you trimmed out of an included group, and every bullet where you
used a non-anchor-profile variant per §2's exception test. If nothing was
omitted in a class, you may skip its rows, but the file must always exist.

## 8. Before you finish

- Copy the job description to `output/<company>-<role>-<date>/job_description.txt`
  as part of writing the output (audit trail).
- Confirm every locked field in `instance.yaml` string-matches `master.yaml`
  for its id — this is what `validate.py` checks, so pre-checking it
  yourself avoids a wasted render cycle.
- Does every summary claim point to a selected bullet on this page (§4)?
  Cut any that don't.
- Any em dash, en dash, or punctuation-style hyphen in the Summary? Rewrite
  it out (see §1.5).
- Report the `output/<slug>/resume.pdf` path and its page count as the first
  line of your result, whether you finished at one page or stopped at the cap
  (see §6a) — the human's next action is to open it.
- Remind the user this is a draft: they should read it before sending
  anywhere.
