---
id: CR-1033
title: Stop pushing PR images from CI
status: Done
assignee:
  - '@stoney'
created_date: '2026-12-18 20:46'
updated_date: '2026-12-19 17:30'
labels: []
dependencies:
  - CR-1034
type: chore
project: plcc-ng-devcontainer
ordinal: 25000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
CI builds both images for every PR and pushes them to ghcr as :pr-N. The build job runs the PR branch's own scripts after logging in to ghcr with a packages: write GITHUB_TOKEN, and that token can push any tag of the published images, not just :pr-N. Today only people with write access push branches, but once containers can push branches and open PRs (CR-1030), a prompt-injected agent could overwrite the images users pull, such as plcc-ng:2. Releases must keep pushing with GITHUB_TOKEN, since ghcr does not take the release App's token, so the fix is that no code from an unmerged branch runs with package write access.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ci.yml builds and smoke-tests both images on a PR without packages: write, a ghcr login, or a push
- [x] #2 release.yml, the release environment, and its secrets are unchanged
- [x] #3 The docs no longer offer :pr-N images, and say how to build and try a PR's image locally
- [x] #4 The existing :pr-N tags are deleted from both image packages
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-18: on plcc-ng-devcontainer branch cr-1033-stop-pushing-pr-images (off origin/main a73966c), uncommitted: ci.yml's build job drops packages: write, the ghcr login, and the push, and builds with build-and-test.sh's default :dev tag; the comment job is gone (ruleset requires only ci-gate, checked through the rules API). Maintainer guide's 'Testing a PR build' now says to build locally; its tag-cleanup section drops pr-{N}. CONTRIBUTING's 'Making a change' updated. The merged central-tracker spec still mentions pr-{N} images; frozen, left as is. actionlint not run (pulling its image was blocked by the permission check). No spec: the ACs settle what to build. Next: verify the docs' devcontainer exec claim with a local build, commit, then the maintainer pushes from the host (workflow change) and deletes the :pr-N tags (AC 4) in ghcr's web UI.

2026-12-18: committed c0ed2b1c (ci) and 962676e2 (docs); maintainer pushed and opened the PR. AC 4 prep: ghcr has pr-1..6, pr-12..14, pr-16 in both devcontainers/plcc-ng and plcc-ng-full, each on its own digest; none is referenced by a release index (checked with the maintainer guide's method over the registry API). GHCR deletes versions, not tags, in the package's versions list (needs package admin); maintainer is deleting them. Next: re-query ghcr to confirm no pr- tags remain and release tags still resolve; finish the local-build check of the docs' devcontainer exec claim.

2026-12-18: PR #19 open; Copilot review clean. Verified the maintainer guide's claim with a minimal config: after devcontainer up, devcontainer exec --workspace-folder opens a shell in the running container. Found while checking: a local build of the plcc-ng image (bash scripts/build-and-test.sh plcc-ng, in this repo's devcontainer) fails in the upstream Python feature: pipx 1.21.8 refuses with 'Cannot write the shared pip path in /usr/local/py-utils/venvs/pipx/... Another account can change /usr/local/py-utils'. Not caused by this branch (it touches no image input). Watching PR #19's CI build to see whether GitHub's runners fail the same way; if they do, ci-gate blocks this PR and every image build, and CR-1026's AC 4 (a real release) is blocked too.

2026-12-18: AC 4 met: maintainer deleted the pr-N versions; ghcr's registry API shows 0 pr- tags in devcontainers/plcc-ng and plcc-ng-full (38 -> 28 tags each), and every release tag (1.0.0 through 2.0.3, 1, 1.0, 2, 2.0, latest) still resolves both its amd64 and arm64 manifests.

2026-12-18: PR #19 CI: changes, test-feature succeeded; build (plcc-ng) failed with exit 1 (job 155452864400; logs need auth, annotations give no cause); build (plcc-ng-full) still running. Likely the same Python-feature pipx failure seen locally; to be confirmed from the job log. If so, ci-gate blocks PR #19 until the image build is fixed, which is separate work (needs a CR of its own, with the maintainer's approval).

2026-12-18: confirmed from the job log (pasted by the maintainer): CI's build (plcc-ng) on PR #19 fails in the upstream Python feature, pipx 1.21.8 'Cannot write the shared pip path in /usr/local/py-utils/venvs/pipx/lib/python3.12/site-packages. Another account can change /usr/local/py-utils', the same failure as the local build. Not caused by this branch. PR #19 is blocked by ci-gate until the image build is fixed; awaiting the maintainer's approval to file a CR for it.

2026-12-19: CR-1034 merged (PR #20). Maintainer merged origin/main into cr-1033-stop-pushing-pr-images on the host and pushed (head 4203b7c7); PR #19's CI re-running with the fixed lock files.

2026-12-19: PR #19 merged as 572a272d. AC 1: PR #19's own CI ran the new ci.yml (both builds and ci-gate succeeded) and ghcr has no pr-19 tag. AC 2: the merge changes only ci.yml, CONTRIBUTING.md and docs/maintainer-guide.md; release.yml, the release environment and its secrets untouched. AC 3: maintainer guide 'Testing a PR build' and CONTRIBUTING updated. AC 4 unchecked again: PR #20 (CR-1034) ran the old ci.yml before #19 merged and pushed pr-20 to both packages (digests 774498f40607, f0acbba0c90f; no release references them). Re-check after the maintainer deletes them.

2026-12-19: AC 4 met again: maintainer deleted pr-20 in both packages; ghcr shows no pr- tags in either (31 tags each), and 2.0.5 and latest still present. The Release run on #19's merge (572a272d) succeeded and published nothing (latest release still v2.0.5), as expected for ci:/docs: commits. All ACs met. Left to check on the next PR that touches the images: it gets no pr-N tag.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CI no longer pushes PR images. ci.yml's build job builds and smoke-tests both images without packages: write, a ghcr login, or a push, and the job that commented :pr-N tags is gone (only ci-gate is required, so no check went missing). Releases still push from release.yml on main, unchanged. The maintainer guide's 'Testing a PR build' now says to build a PR's image locally with scripts/build-and-test.sh, and CONTRIBUTING links to it. All pr-N versions (pr-1..6, 12..14, 16, 20) were deleted from both image packages after checking no release referenced them. Merged as PR #19 (572a272d); its own CI left no pr-19 tag. Along the way, PR #19's image builds exposed a pipx break in the Python feature, fixed under CR-1034.
<!-- SECTION:FINAL_SUMMARY:END -->
