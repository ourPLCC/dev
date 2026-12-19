---
id: CR-1034
title: Image builds fail installing the Python feature (pipx 1.21.8)
status: Done
assignee:
  - '@stoney'
created_date: '2026-12-18 21:08'
updated_date: '2026-12-19 17:32'
labels: []
dependencies: []
type: fix
project: plcc-ng-devcontainer
ordinal: 26000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Neither image can be built. The Python feature both images pin (1.8.0, by digest in the image lock files) installs pipx unpinned, and pipx 1.21.8 refuses to install: "Cannot write the shared pip path in /usr/local/py-utils/venvs/pipx/... Another account can change /usr/local/py-utils". Every PR that touches the images fails CI (first seen on PR #19, 2026-12-18), and the next release cannot build its images.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Both images build and pass their smoke tests
- [x] #2 The CR records the cause
- [x] #3 The images pin a Python feature version that handles pipx's directory trust check
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-18: cause: images pin the Python feature 1.8.0 (lock files, by digest), which installs pipx unpinned and leaves /usr/local/py-utils group-writable while pipx runs; pipx 1.21.8 refuses a PIPX_HOME another account can change. Upstream Python feature 1.8.2 keeps PIPX_HOME owned by root while pipx runs 'so pipx's directory trust checks pass' (install.sh lines 1023-1025 on main). test-feature passed on PR #19 because the feature test resolves python:1 to the newest version, not the image lock. On branch cr-1034-fix-python-feature-pipx (off origin/main a73966c), uncommitted: devcontainer upgrade bumps only the Python feature, 1.8.0 -> 1.8.2, in both image lock files. Building both images locally to verify. Open with the maintainer: the feature still installs the newest pipx, so AC 3 is met only in the sense that the pinned feature is written for pipx's trust check.

2026-12-18: AC 3 reworded by the maintainer's decision: the Python feature has no option to pin pipx, so the criterion is now that the images pin a feature version that handles pipx's directory trust check (1.8.2). AC 2 met by the cause note above.

2026-12-18: AC 1 and AC 3 met locally: with Python feature 1.8.2 in both lock files, bash scripts/build-and-test.sh passed for plcc-ng (10/10 smoke checks) and plcc-ng-full (12/12), both installing pipx 1.21.8, the version that failed CI. Committed as ff on branch cr-1034-fix-python-feature-pipx, unpushed. Merging it releases 2.0.4 (fix:), which may also serve as CR-1026's AC 4 release. Next: maintainer pushes and opens the PR; CI's builds confirm on GitHub's runners; after merge, rebase or re-run PR #19 (CR-1033).

Correction to the note above: the commit is c35b291f, not 'ff'.

2026-12-19: PR #20 passed CI (both image builds on GitHub's runners) and was merged by the maintainer at 12:46 UTC as fbe44724. Release run on main started 12:46:09 UTC; expected to publish 2.0.4. Next: confirm the release published images and feature, then close CR-1034 (and check CR-1026's AC 4 against the same run).

2026-12-19: Release run on fbe44724 succeeded in every job (plan, 4 builds on amd64 and arm64, release, publish-images x2, publish-feature) and published v2.0.5 (GitHub release 13:03 UTC). ghcr: plcc-ng and plcc-ng-full 2.0.5, 2.0, 2 and latest all point at one new index each (amd64, arm64, plus an 'unknown' attestation entry). Feature stays 1.0.5 (unchanged, so nothing new to publish). For triage at close, found while checking: v2.0.4 (2026-10-08, 'update plcc-ng to 2.0.4') was tagged and its CHANGELOG committed, but run 37811425126 skipped publish-images and no GitHub release v2.0.4 exists, so 2.0.4 images were never published. 2.0.5 is built from main and so carries that plcc-ng 2.0.4 update. Cause unknown (job logs need auth): the release job succeeded but publish-images' condition (release.outputs.published == 'true') was false. Today's release published normally.

2026-12-19, cause of the missing 2.0.4 found (run 37811425126): attempt 1's release job failed at 17:02 UTC after semantic-release had pushed the 2.0.4 CHANGELOG commit and tag (17:01:49), so no GitHub release and publish-images skipped. Attempt 2 (re-run, 17:31) used the run's original SHA, saw 'local branch main is behind the remote one', published nothing, and turned the run green, hiding the failure. Why attempt 1 failed is unknown (its log not read; same week as the CR-1023..1026 protections work; today's release worked). For triage: re-running a release job after semantic-release has pushed a tag is a silent no-op; the maintainer guide does not say so or how to recover by hand.

2026-12-19: triage at close: the re-run warning became CR-1035 (docs). The 2.0.4 cause hunt was dropped: 2.0.5 shipped everything 2.0.4 had.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Neither image could be built: the Python feature both images pinned (1.8.0) installs the newest pipx while /usr/local/py-utils is group-writable, and pipx 1.21.8 refuses a home another account can change. Upgraded the Python feature to 1.8.2 in both image lock files (nothing else changed); 1.8.2 keeps that directory owned by root while pipx runs. Verified with local builds (smoke tests 10/10 and 12/12, both with pipx 1.21.8), PR #20's CI, and the release: merged as fbe44724, released as v2.0.5, with both images under 2.0.5, 2.0, 2 and latest. Found along the way: v2.0.4 (October) was tagged but never published, because a re-run of its failed release job silently did nothing; 2.0.5 supersedes it, and the missing warning is CR-1035.
<!-- SECTION:FINAL_SUMMARY:END -->
