---
id: CR-1029
title: Push from the devcontainer through gh and shared volumes
status: In Progress
assignee:
  - '@stoney'
created_date: '2026-10-13 13:54'
updated_date: '2026-12-19 23:15'
labels: []
dependencies:
  - CR-1027
  - CR-1031
references:
  - ../../dev-docs/specs/2026-10-13-devcontainer-permissions-design.md
type: chore
project: plcc-ng-demo
ordinal: 21000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Nobody can push from inside plcc-ng-demo's devcontainer, so every push happens on the host, and agents can't push a branch or open a PR. The devcontainer's initializeCommand also runs POSIX shell on the host and bind-mounts a host folder, which rules out Windows hosts and Codespaces. plcc-ng-demo does not release, so its rulesets come with this CR instead of a separate protections CR.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Rulesets: main requires a pull request and blocks force-push and deletion; all tags block every push
- [ ] #2 The devcontainer applies the spec's 'How the credential reaches the container' and 'Where the shared clones live', as plcc-ng's does
- [ ] #3 bin/install/shared-clones.bash clones dev and change-requests idempotently under flock
- [ ] #4 .claude/settings.json denies the commands the spec lists
- [ ] #5 .gitattributes starts with * text=auto eol=lf
- [ ] #6 CONTRIBUTING.md describes the volumes in place of the ../dev clone
- [ ] #7 In a rebuilt local container, a smoke test passes: push a branch and open a PR with gh, list CRs with backlog task list, push a tracker change with bin/push.bash, and see a direct push to main rejected. The full Verification checklist runs only for plcc-ng, in CR-1027, since this repo's devcontainer changes copy plcc-ng's.
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-10-13: AC 7 narrowed from the full Verification checklist on three hosts to a smoke test, by the maintainer's decision; CR-1027 runs the full checklist.

AC 1 met by CR-1031's work (2026-10-13): plcc-ng-demo's main ruleset requires a PR and blocks force-push and deletion, and its tags ruleset blocks creation, update, and deletion; an org owner's direct push to main and tag push were both rejected.

2026-12-18: started on plcc-ng-demo branch cr-1029-push-from-devcontainer (off main 6b678c3, no commits yet). Surveyed plcc-ng's cr-1027 (a66c866f) and languages-ng's cr-1028 (d2fa76b2): shared-clones.bash and backlog.bash are byte-identical between them; claude-imports.bash already matches both. plcc-ng-demo has no tests, no bats, no CI, and no .gitattributes, so where tests go is the open decision. Next: maintainer approves the adaptation plan, then implement test-first.

2026-12-18: implemented on plcc-ng-demo branch cr-1029-push-from-devcontainer, 6 commits (fe1ec30e..6473bee1), unpushed. Maintainer chose option A for tests: this repo had none, so added bin/install/bats.bash (bats 1.11.0, as languages-ng), bin/test.bash, and bin/tests/ with languages-ng's two .bats files minus the bats-tmpdir load; 23/23 pass, each watched failing before its script was added. shared-clones.bash and backlog.bash byte-identical to plcc-ng a66c866f. devcontainer.json differs from languages-ng d2fa76b2 only in name, image (plcc-ng:2, unpinned as before), no shellcheck feature, plcc-ng-demo-claude volume, and safe.directory ${containerWorkspaceFolder}; github-cli lock entry copied from plcc-ng. .gitattributes is new; no file needed renormalizing. AC 2-6 met on the branch, pending merge in the cutover; AC 7 (smoke test) after it, in a rebuilt container.

Whole-branch review found one defect, fixed in 6473bee1: bats.bash led postCreateCommand's && chain, so an offline first build failed postCreateCommand and skipped postStart/postAttach (the SSH socket removal). It now warns and continues.

For triage at close: (1) languages-ng (CR-1028) has the same bats.bash-first postCreateCommand; port 6473bee1 there. (2) The org guide's #working-in-a-devcontainer anchor lands with dev's step 3 (as in CR-1028). (3) Copied from plcc-ng, still deferred there: the lock test's unbounded wait loop (bin/tests/shared-clones.bats:165), a clone killed mid-checkout passing as complete, and a hanging fetch holding the shared lock until TCP timeout. (4) No CI runs this repo's new bats suite.

2026-12-18: branch pushed from the host; draft PR https://github.com/ourPLCC/plcc-ng-demo/pull/9 (merge only in the cutover, after dev's step 3). Next: address review comments (e.g. Copilot) if any; smoke test (AC 7) after the cutover.

2026-12-19, from CR-1030's review: postCreateCommand runs bin/install/backlog.bash inside the 'if shared-clones.bash; then ...' branch with no fallback. Offline with the volumes already filled, shared-clones succeeds but npm cannot install backlog, so postCreateCommand fails and skips postStart and postAttach (the SSH socket removal). Present on plcc-ng-demo's pushed cr-1029 (6473bee1). plcc-ng-devcontainer fixed it in 06f99741 (CR-1030): wrap the step as { backlog.bash || echo '...' >&2; }, and CONTRIBUTING says to rerun just that script; port it here.

2026-12-19: ported plcc-ng-devcontainer's 06f99741 as 16fe6ad3 on cr-1029-push-from-devcontainer: a failed backlog install now warns and postCreateCommand goes on; CONTRIBUTING says to rerun just that script. bin/test.bash 23/23. Unpushed.

2026-12-19: PR #9 head is 16fe6ad3, open, draft, mergeable_state clean, no CI runs (known; see triage item 4). Copilot's 2026-12-18 review: no inline issues; one 'closer look' that fresh dev clones get no core.hooksPath. No change needed: the spec ('Where the shared clones live') sets hooksPath only on change-requests; dev's hooks run bin/check.py, which checks only backlog/, and that moves to change-requests in the split; dev takes changes only through PRs, where its check.yml runs check.py. The PR merges only in the cutover, after the split.
<!-- SECTION:NOTES:END -->
