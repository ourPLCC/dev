---
id: CR-1035
title: Warn against re-running a release that failed after tagging
status: Done
assignee:
  - '@stoney'
created_date: '2026-12-19 17:32'
updated_date: '2026-12-19 17:37'
labels: []
dependencies: []
type: docs
project: plcc-ng-devcontainer
ordinal: 27000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In October, the 2.0.4 release run failed after semantic-release had pushed the version tag and changelog commit but before it created the GitHub release, so publish-images was skipped. Re-running the failed job checked out the original commit, found main behind, published nothing, and turned the run green, so nobody noticed that 2.0.4 never shipped (found 2026-12-19 under CR-1034). The maintainer guide does not warn about this or say how to recover.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The maintainer guide's release section says not to re-run a release job once main has moved past the run's commit, and how to tell
- [x] #2 It gives a recovery that publishes through the Release workflow: merge an empty fix: commit so the next patch release publishes the images and the GitHub release
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-19: ACs reworded while drafting. Old AC 1 tied the danger to the tag; a re-run is a silent no-op whenever main has moved past the run's commit (the @semantic-release/git commit is pushed before the tag, and any later merge does the same). Old AC 2's by-hand recovery (imagetools create outside Actions) needs a ghcr write credential maintainers may not have; whether the org's classic-PAT block covers ghcr is unverified, so the guide recovers through the next fix: release instead, as 2.0.5 did for 2.0.4.

2026-12-19: committed f3266948 on branch cr-1035-warn-release-rerun (off origin/main 572a272d), unpushed: new subsection 'When the release job fails' under 'How a release happens' in docs/maintainer-guide.md. Both ACs met on the branch. Next: maintainer pushes and opens the PR (docs: commit, releases nothing), merges, then close.

2026-12-19: merged as PR #21 (5c460385). No notes to triage.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added 'When the release job fails' to the maintainer guide's 'How a release happens': don't re-run a failed release job once main has moved past the run's commit (semantic-release pushes the changelog commit and tag before the GitHub release, and a re-run then publishes nothing and goes green, which is how 2.0.4 was lost); how to tell; and the recovery, merging an empty fix: commit so the next patch release publishes through the Release workflow. Both ACs were reworded while drafting (see notes). Merged as PR #21.
<!-- SECTION:FINAL_SUMMARY:END -->
