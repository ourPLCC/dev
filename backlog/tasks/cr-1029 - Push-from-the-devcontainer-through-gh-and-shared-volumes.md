---
id: CR-1029
title: Push from the devcontainer through gh and shared volumes
status: In Progress
assignee:
  - '@stoney'
created_date: '2026-10-13 13:54'
updated_date: '2026-12-18 19:44'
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
<!-- SECTION:NOTES:END -->
