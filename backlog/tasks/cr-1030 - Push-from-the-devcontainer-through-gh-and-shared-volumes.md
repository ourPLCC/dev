---
id: CR-1030
title: Push from the devcontainer through gh and shared volumes
status: In Progress
assignee:
  - '@stoney'
created_date: '2026-10-13 13:54'
updated_date: '2026-12-19 17:58'
labels: []
dependencies:
  - CR-1026
  - CR-1027
  - CR-1033
references:
  - ../../dev-docs/specs/2026-10-13-devcontainer-permissions-design.md
type: chore
project: plcc-ng-devcontainer
ordinal: 22000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Nobody can push from inside plcc-ng-devcontainer's devcontainer, so every push happens on the host, and agents can't push a branch or open a PR. The devcontainer's initializeCommand also runs POSIX shell on the host and bind-mounts a host folder, which rules out Windows hosts and Codespaces.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The devcontainer applies the spec's 'How the credential reaches the container' and 'Where the shared clones live', as plcc-ng's does
- [ ] #2 bin/install/shared-clones.bash clones dev and change-requests idempotently under flock
- [ ] #3 .claude/settings.json denies the commands the spec lists
- [ ] #4 .gitattributes starts with * text=auto eol=lf
- [ ] #5 CONTRIBUTING.md describes the volumes in place of the ../dev clone
- [ ] #6 In a rebuilt local container, a smoke test passes: push a branch and open a PR with gh, list CRs with backlog task list, push a tracker change with bin/push.bash, and see a direct push to main rejected. The full Verification checklist runs only for plcc-ng, in CR-1027, since this repo's devcontainer changes copy plcc-ng's.
- [ ] #7 In a Codespace on this repo, a workflow pushed on a branch cannot push to the published ghcr packages (devcontainers/plcc-ng, devcontainers/plcc-ng-full, features/plcc-ng); if GitHub offers no way to stop it, CONTRIBUTING.md tells contributors not to run agents in a Codespace on this repo, and says why
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-10-13: AC 6 narrowed from the full Verification checklist on three hosts to a smoke test, by the maintainer's decision; CR-1027 runs the full checklist.

2026-12-18: started on plcc-ng-devcontainer branch cr-1030-push-from-devcontainer (off origin/main a73966c, no commits yet). Surveyed plcc-ng-demo cr-1029 (6473bee1) and plcc-ng cr-1027 (f189fbef): shared-clones.bash and backlog.bash byte-identical between them; this repo's claude-imports.bash differs from theirs only by its two SPDX header lines. This repo has no bats, no bin/tests, and no CI for bin/; ci.yml builds images and tests the feature only. Open questions for the maintainer before implementing: (1) ci.yml's build job runs PR-branch scripts (scripts/build-and-test.sh) after logging in to ghcr with a packages: write GITHUB_TOKEN, so once a container can push a branch and open a PR, that branch can push any tag of the published images, not just :pr-N; it touches the release path, so not changed here without approval. (2) CR-1027's note asks to fold the Codespaces packages: write gap into CR-1030 as a criterion; needs approval. Next: maintainer approves the adaptation plan, then implement test-first.

2026-12-18: maintainer confirmed the adaptation plan (byte-identical scripts; tests in bin/tests/ with bats.bash and bin/test.bash; devcontainer CLI install warns and continues; maintainer-guide 'not a Codespace' line fixed) and approved adding AC 7 for the Codespaces packages: write gap from CR-1027's note. Web search found no support for pushing to ghcr with a GitHub App token (community reports 'installation not allowed to Write organization package'); fine-grained PATs lack packages, and classic PATs are blocked for the org. So releases must keep pushing images with GITHUB_TOKEN, this repo's Actions keep write access to the packages, and a workflow pushed from a Codespace can likely still publish: AC 7's fallback (CONTRIBUTING warning) may be the outcome. The ci.yml build-job question (PR-branch code with packages: write) is still open with the maintainer.

2026-12-19: CR-1033 (stop pushing PR images, PR #19), CR-1034 (Python feature fix, released as v2.0.5) and CR-1035 (release re-run warning, PR #21) are Done. Branch cr-1030-push-from-devcontainer moved to origin/main 5c460385 (it had no commits), with no upstream. Comparison refs kept as refs/port/{demo,demo-main,plcc-ng}; delete at close. Next: step 4, implement test-first per the approved plan, including AC 7.

2026-12-19: step 4 implemented on cr-1030-push-from-devcontainer, 5 commits 0add748d..cdee5cbf off main 5c460385, unpushed. bin/ scripts and tests byte-identical to plcc-ng-demo 6473bee1 (except this repo's claude-imports.bash, unchanged); bin/test.bash 23/23, each test file watched failing before its script. devcontainer.json differs from plcc-ng-demo's only in name, base image, the Node and Docker-in-Docker features (moby comment kept), the plcc-ng-devcontainer-claude volume, and the devcontainer CLI install, which now warns and continues. Built and started in Docker-in-Docker: gh 2.108.0 on Ubuntu 26.04, both volumes cloned and owned by vscode (change-requests still resolves through GitHub's redirect to dev), backlog 1.53.0 = pin, hooksPath set, no SSH socket, git push with gh logged out fails at once without a prompt. AC 7: CONTRIBUTING warns against running agents in a Codespace on this repo; no GitHub setting found to stop a Codespace-pushed workflow from publishing (see the earlier ghcr credential note). Found and fixed along the way: the Docker Desktop disk filled to 100% with this session's test images, which made the devcontainer CLI silently skip postCreate/postStart (its marker mkdir failed); pruned. Next: whole-branch review.

2026-12-19: whole-branch review (fresh reviewer, read-only) found one defect, fixed in 06f99741: an offline backlog install failed postCreateCommand when the shared clones already existed, skipping postStart and postAttach. Shared with plcc-ng, languages-ng and plcc-ng-demo; noted on CR-1027, CR-1028 and CR-1029. Everything else checked correct: byte-identity and modes of bin/, 23/23 tests, devcontainer.json against the spec (GIT_CONFIG_COUNT, helpers, volumes, grants, no initializeCommand), lock entry, deny rules, .gitattributes, REUSE coverage, docs claims, no stale ../dev or no-Codespaces mentions, commit messages. Branch: 6 commits 0add748d..06f99741, unpushed. For triage at close: (1) the deferred defects copied from plcc-ng (unbounded lock-test loop, clone killed mid-checkout passing, hanging fetch holding the lock); (2) no CI runs bin/tests; (3) the org-guide #working-in-a-devcontainer anchor lands with dev's step 3; (4) AC 7 rests on the CONTRIBUTING warning, since no GitHub setting was found to stop a Codespace-pushed workflow from publishing. Next: maintainer pushes and opens a draft PR (merge only in the cutover); AC 6 smoke test after the cutover.

2026-12-19: branch pushed by the maintainer; PR https://github.com/ourPLCC/plcc-ng-devcontainer/pull/22 at 06f99741 (opened as ready for review, not draft). Merge only in the cutover, after dev's step 3. Next: address review comments if any; AC 6 smoke test after the cutover, in a rebuilt container.

2026-12-19: PR #22 converted to draft by the maintainer; no review comments yet. Parked until the cutover.

2026-12-19: PR #22's CI passed (changes, test-feature, both builds skipped their image steps, ci-gate success). Copilot's review check has no conclusion and no comments yet.
<!-- SECTION:NOTES:END -->
