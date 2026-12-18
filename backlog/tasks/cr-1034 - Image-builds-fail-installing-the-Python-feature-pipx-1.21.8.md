---
id: CR-1034
title: Image builds fail installing the Python feature (pipx 1.21.8)
status: In Progress
assignee:
  - '@stoney'
created_date: '2026-12-18 21:08'
updated_date: '2026-12-18 21:08'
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
- [ ] #1 Both images build and pass their smoke tests
- [ ] #2 The CR records the cause
- [ ] #3 The fix does not rely on whichever pipx version is newest happening to work
<!-- AC:END -->
