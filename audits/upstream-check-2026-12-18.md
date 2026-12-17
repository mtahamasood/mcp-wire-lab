# Has a new MCP protocol version come out since mcp-wire-lab pinned its sources?

Research date: 2026-12-18, on the owner's request ("research if a new version of the MCP protocol has
come up since this project was made, and what it would take to incorporate it as per its
objectives"). Done by a research agent (Opus, effort high), read-only: nothing in the repo was
changed, and upstream was cloned (spec and servers, blobless) into a scratch directory outside it.
The controller spot-checked the verdict the same day: the spec repo's GitHub releases list
`2026-07-28` as Latest, and npm lists `@modelcontextprotocol/client` 2.6.0 (2026-12-17). The dated
follow-ups are in `specs/roadmap.md`, *Upstream watch*.

## Verdict

**No.** No protocol revision newer than 2026-07-28 has been released, and there is no release
candidate. 2026-07-28 is still "current". The next revision, **2027-03-30**, is scheduled, and its
soft freeze is on **2027-01-15**. Today its draft holds almost nothing (two small schema fixes), so
nothing can be built against it yet.

After the pin, upstream did publish **editorial errata** to the 2026-07-28 text and one example
fix in the 2025-11-25 text. None of them changes the wire: there is no new, removed or changed
message, field, transport rule or lifecycle rule.

The SDK (2.3.1 → 2.6.0) and the everything server (2.0.0 → 2.4.1) have moved a lot. That matters
more to this project than the spec does.

## Pins verified in the repo

| Pin | Value | Date of the commit |
| --- | --- | --- |
| `vendor/spec` | `1155ca460e5097019f32769b38dcba194432e2fb` | 2026-10-17 |
| `vendor/servers` | `51b6382a3e827aceb6bce430b1208d69b93d95ea` (release v2.0.0; everything 2.0.0, lockfile SDK 2.3.1) | 2026-10-19 |
| `clients/sdk` | `@modelcontextprotocol/client` 2.3.1 | npm 2026-10-05 |

The schema revisions in the pin are 2024-11-05, 2025-03-26, 2025-06-18, 2025-11-25, 2026-07-28 and
draft. This matches the brief and mission P1/P7.

## Evidence

### 1. No newer revision

- The spec repo tags (`git ls-remote --tags`, 2026-12-18) end at `2026-07-28` and
  `2026-07-28-RC`. There is no `2027-*` tag and no RC tag.
  https://github.com/modelcontextprotocol/modelcontextprotocol/tags
- The GitHub releases list "2026-07-28" (2026-07-28T16:47Z) as Latest. The previous pre-release
  was "2026-07-28 RC" (2026-05-29).
  https://github.com/modelcontextprotocol/modelcontextprotocol/releases
- The spec site, fetched 2026-12-18, says: "The **current** protocol version is **2026-07-28**."
  https://modelcontextprotocol.io/specification/versioning
- The spec repo's main is at `22b2c1a` (2026-12-17), 194 commits past the pin. The 2026-07-28
  release tag (`5f5440bb`) is an ancestor of the pin.

### 2. The next revision is scheduled, not drafted

- Blog post "A More Predictable Release Cycle for MCP", 2026-11-11 (Delimarsky, Soria Parra):
  "For the next release, we're targeting **March 30, 2027** - expect MCP version `2027-03-30`".
  The post also gives the cadence: releases on the last Tuesday of March and September, with
  2027-09-28 after that. https://blog.modelcontextprotocol.io/posts/mcp-release-cycle/
  (source: `blog/content/posts/mcp-release-cycle.md` in the spec repo)
- The release-cycle page, added 2026-11-26 (SEP-3398, Accepted), sets the milestones relative to
  the release:
  - soft freeze 2.5 months before; included SEPs must be Final and merged by then
  - Tier 1 SDK betas 1.5 months before
  - hard freeze 1 month before

  https://modelcontextprotocol.io/community/release-cycle
- The releases page, fetched 2026-12-18, shows release 2027-03-30 in "CM review", with "Soft
  freeze on January 15, 2027" and **no SEPs listed as included yet**.
  https://voting.modelcontextprotocol.io/p/releases
- By that schedule, the SDK betas land around mid-February 2027 and the hard freeze around the end
  of February 2027. These two dates are my arithmetic; the page does not publish them.

### 3. Draft vs the pin: almost unchanged

The only draft changes since the pin (`schema/draft`, `docs/specification/draft/changelog.mdx`):

- The optional `_meta` is restored on `CreateMessageRequestParams`, `ElicitRequestFormParams`,
  `ElicitRequestURLParams`, `ElicitResult` and `ListRootsResult`. It had been dropped by mistake in
  2026-07-28 (issue #3468, PR #3469, 2026-11-06).
  https://github.com/modelcontextprotocol/modelcontextprotocol/issues/3468
- The Client ID Metadata Document reference moves to draft-03 (PR #3521, 2026-11-09). This is
  OAuth, which is a project non-goal.
- The rest is description wording and new examples.

### 4. Pinned texts changed after the pin: errata only

**`schema/2026-07-28/schema.json`** changed in 3 lines, all description strings:

- `InvalidParamsError`: invalid tool arguments are now reported as tool execution errors
  (`isError`), not as -32602. Logging and sampling are marked deprecated.
- `PrimitiveSchemaDefinition`: multi-select enum arrays are allowed.
- `Tool.inputSchema`: guidance on `oneOf` composition.

There is no structural change to any type, so the tap's validation result would not change.
Commits: 38353251 (2026-11-06, PR #3185) and 2bbace55 (2026-11-24, PR #3586).

**`docs/specification/2026-07-28/*.mdx`**: 21 pages were edited by PRs #3516, #3552 (2026-11-16),
#3556 (2026-11-18), and #3586, #3587 (2026-11-24). The edits are:

- anchor renames such as `#meta` → `#_meta`
- deprecation labels for sampling, roots, logging and DCR
- corrected examples: list_changed notifications now carry `subscriptionId` in `_meta`, and the
  `tools/list` request example shows the required `_meta` keys
- "form-mode elicitation MAY omit `mode`", which aligns with the schema
- the changelog now lists `server/discover` among the `CacheableResult` producers

These are corrections that bring the prose in line with the schema the project already checks
against, not new rules.

**`docs/specification/2025-11-25/server/tools.mdx`**: one example moved `annotations` out of
`resource` (PR #3462, 2026-10-28). The 2025-11-25 schema itself is unchanged.

**SEP-2663** (the tasks extension behind `tap/schemas/2026-07-28/sep-2663-tasks.json`) is unchanged
since the pin.

**Project impact of the errata.** I grepped `docs/`, `client/`, `clients/sdk/src` and `tap/`:
nothing teaches the wording that changed (invalid-args-as-32602, "primitive types only",
`includeContext`). The renamed anchors are not used by the project, because it cites by
`path:line`.

### 5. SDK and everything-server releases since the pin

**`@modelcontextprotocol/client`:** 2.4.0 (2026-10-23), 2.5.0 (2026-12-08), 2.6.0 (2026-12-17).
https://github.com/modelcontextprotocol/typescript-sdk/releases

- 2.4.0 adds Skills over MCP (SEP-2640) and enforces the `x-mcp-header`-on-number rejection.
- 2.5.0:
  - adds experimental extensions and OpenTelemetry in `_meta`
  - a `structuredContent`-only result now gets a text block **on the wire**
  - stricter `x-mcp-header` checks
- 2.6.0 adds experimental Events (SEP-3415), tasks, and skills via `extensions`.

None of these is a protocol revision; all target 2025-11-25 and 2026-07-28.

**servers:** releases v2.1.0 (2026-10-25) to v2.8.0 (2026-12-11), 1,033 commits past the pin.
`@modelcontextprotocol/server-everything` goes from 2.0.0 to 2.4.1 (npm, 2026-12-05). The lockfile
SDK goes from 2.3.1 to 2.5.0. 82 files changed under `src/everything` (+5,904/−341). The notable
changes:

- It serves the **Events extension (SEP-3415) on 2026-07-28** (21f18cb4, 2026-11-23).
  SEP-3415 is Final and registered as an extension (PRs #3415 and #3568, 2026-11-19 and
  2026-11-20).
- It binds the HTTP transports to loopback by default (41a758c2, 2026-11-04).
- It evicts idle Streamable HTTP sessions (a1137b8e, 2026-11-18).
- Every tool input property gets a description (2a730970, 2026-11-04). This changes the
  `tools/list` bytes the lessons show.
- **Security fix GHSA-38j4-j742-j7r3** (low; published 2026-11-18): the SSRF guard in
  `gzip-file-as-resource` missed NAT64 addresses. The pinned server has this flaw. Impact on a
  local lab is small, but the project runs this server.
  https://github.com/modelcontextprotocol/servers/security/advisories/GHSA-38j4-j742-j7r3

### 6. What a re-pin would break today (measured)

I ran `tools/check_citations.py`'s own regex and resolution rule against the upstream heads (script
in the appendix). At the current pins, all 298 spec citations resolve (control run).

| Re-pin to | Citations broken | Where |
| --- | --- | --- |
| spec main `22b2c1a` | **16 of 298** | walkthrough 06-era-2026 ×8, 06-sdk-2026 ×4, `client/modern.py` ×3, walkthrough 07 ×1 |
| servers main `172e0d5` | **about 96 of 140** source citations, plus the 18 into `node_modules/@modelcontextprotocol/server` (lockfile 2.3.1 → 2.5.0) | walkthroughs 07 ×31, 02 ×24, 03 ×22, 06 ×11, 01 ×8 and others; lessons 01, 03, 06, 07 |

The 16 spec breaks are line shifts in `2026-07-28/basic/index.mdx`, `progress.mdx`,
`versioning.mdx`, `resources.mdx`, `caching.mdx` and `streamable-http.mdx`.

## Project impact if you chose to move anyway

The spec errata alone do not justify a phase. If the owner wants current sources, a "re-pin" phase
done the project's way would contain:

1. **Spec first.** Add a register row and amend P1/P7, the new pins and their reason. A phase spec
   under `specs/phases/09-*` would hold:
   - deliverables: new pins; re-anchored citations; lesson and walkthrough text where the wire
     changed
   - C/J rows for each behaviour that changed: `tools/list` descriptions, the loopback bind,
     `structuredContent` text blocks, and whether Events gets taught or listed as a non-goal

   Then the Opus spec review.
2. **Pins.** Update the `vendor/spec` and `vendor/servers` submodules, the `clients/sdk` lockfile
   (2.3.1 → 2.5.0 or 2.6.0, matching the server's lockfile to keep the one-generation P1 rule),
   and bootstrap's version check.
3. **Tests first.** Record tours at the new pins and diff them with `tap.diff` against the old
   tours, to list every byte change before touching docs. Update the e2e expectations (G4 tests
   anchor on lesson phrases).
4. **Fix the citations.** Spec: 16 (small). Servers: about 114 (large and tedious).
5. **Atlas and tap.check.** `schema.json` for 2026-07-28 is structurally unchanged, so no checker
   change is needed. The atlas is regenerated.
6. **Gate, adversarial review, learner walk** on the changed lessons (01, 02, 03, 05, 06, 07).

**Size: medium-large.** The size comes from the server and SDK moves (about 130 citations, changed
`tools/list` bytes, Events on the modern era, HTTP behaviour), not from the spec.

**Risks:**
- G4 phrase anchors break.
- SDK 2.5's wire-visible `structuredContent` change affects lesson 05/06 SDK traces.
- The loopback bind or the idle-session eviction may change lesson 07's HTTP tours.
- Phase 8 Stage F (the owner sitting) is the current stop point, and re-pinning before it would
  invalidate what is being rehearsed.

## What to track upstream

- **2027-03-30 release:**
  - soft freeze 2027-01-15 (the included-SEP list appears then)
  - Tier 1 SDK betas about mid-February 2027
  - hard freeze about the end of February 2027
  - release 2027-03-30

  https://voting.modelcontextprotocol.io/p/releases
- **SEPs most relevant to a wire-level lab** (open PRs, state on 2026-12-18):
  - SEP-2792, per-request user language preference: label **accepted**, transport.
    https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2792
  - SEP-3570, promote tasks into the core protocol: draft, created 2026-11-20. This would touch
    lesson 06's hand-written SEP-2663 tasks schema.
    https://github.com/modelcontextprotocol/modelcontextprotocol/pull/3570
  - SEP-2598, pluggable transports: in-review.
    https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2598
  - SEP-3609 (host validation for DNS rebinding in Streamable HTTP) and SEP-3602 (HTTPS for
    protected endpoints): both new, created 2026-12-01 and 2026-11-29, no labels. They would touch
    lesson 07.
  - SEP-2293, completions metadata: in-review.
  - SEP-3646, HTTP/2 over stdio: just opened, 2026-12-16.
- **Already Final as extensions** (not core): SEP-3415 Events, SEP-2640 Skills, SEP-2663 Tasks. The
  everything server now serves Events.
- The deprecations in 2026-07-28 (sampling, roots, logging) are eligible for removal after 12 months
  under SEP-2596, so not before about 2027-07-28. A removal could appear in 2027-09-28 at the
  earliest.

## Recommendation

**Not needed now.** Wait for the 2027-03-30 RC/SDK betas (about mid-February 2027) and then do one
phase: a new revision (likely a lesson-08 era delta) together with the server and SDK re-pin, so the
~130 citation re-anchors are paid once.

Before then, at most:
- record in the register that the pinned 2026-07-28 text has received editorial errata, with no wire
  change, and note the date checked
- optionally note GHSA-38j4-j742-j7r3 in the README's server-pin section

Re-check after the soft freeze on 2027-01-15, when the scope of 2027-03-30 is published.

Confidence:
- High that no newer revision or RC exists (tags, releases and spec site all agree).
- High that the errata are non-wire (diffed).
- Medium on the 2027-03-30 content, which is not frozen yet.

## Could not confirm

- The exact mid-February and end-of-February 2027 milestone dates. The releases page shows only the
  soft freeze and release dates; the others are computed from the release-cycle rules.
- Whether SEP-2792's "accepted" label means it is slated for 2027-03-30. The releases page lists no
  SEPs yet.
- The live blog URL path: I read the post from the spec repo source and did not fetch it from
  blog.modelcontextprotocol.io.
- Whether the project's e2e expectations or G4 anchors would break on a re-pin. I measured
  citations only; I did not run the gate or record tours at the new pins.

## Appendix: the citation-break measurement

Run from the repository root against a clone of the upstream repository (`git clone --filter=blob:none`),
naming the ref to test and the citation root (`spec` or `servers`):

```
python3 repin_sim.py <repo-root> <upstream-clone> <ref> <root>
```

It reuses `tools/check_citations.py`'s own pattern and file list, and counts a citation as broken when
the cited line at that ref no longer holds its quoted fragment. Re-run it at each check below to see
what a re-pin would cost.

```python
import re, subprocess, sys, collections
from pathlib import Path
repo=Path(sys.argv[1]); up=sys.argv[2]; ref=sys.argv[3]; sub=sys.argv[4]
sys.path.insert(0,str(repo/"tools"))
from check_citations import CITATION,_scanned_files,_unescape
cache={}
def lines(rel):
    if rel not in cache:
        r=subprocess.run(["git","-C",up,"show",f"{ref}:{rel}"],capture_output=True,text=True)
        cache[rel]=None if r.returncode else r.stdout.split("\n")
    return cache[rel]
tot=0;bad=collections.Counter();files=collections.Counter()
for f in _scanned_files(repo):
    try: t=f.read_text()
    except Exception: continue
    for m in CITATION.finditer(t):
        if m.group(1)!=sub: continue
        tot+=1; rel=m.group(2); n=int(m.group(3)); frag=_unescape(m.group(4))
        L=lines(rel)
        ok = L is not None and n<=len(L) and frag in L[n-1]
        if not ok: bad[str(f.relative_to(repo))]+=1; files[rel]+=1
print("total",sub,"citations",tot,"broken at",ref,":",sum(bad.values()))
for k,v in bad.most_common(): print("  in",k,v)
for k,v in files.most_common(): print("  target",k,v)
```

