---
id: CR-1035
title: Warn against re-running a release that failed after tagging
status: In Progress
assignee:
  - '@stoney'
created_date: '2026-12-19 17:32'
updated_date: '2026-12-19 17:33'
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
- [ ] #1 The maintainer guide's release section says not to re-run a release job that failed after its version tag was pushed, and how to tell
- [ ] #2 It gives the manual recovery: create the GitHub release for the tag, then build the multi-arch image tags as publish-images does
<!-- AC:END -->
