---
id: CR-1026
title: Apply GitHub-side protections for container push access
status: Done
assignee:
  - '@StoneyJackson'
created_date: '2026-10-13 13:54'
updated_date: '2026-12-19 23:34'
labels: []
dependencies: []
references:
  - ../../dev-docs/specs/2026-10-13-devcontainer-permissions-design.md
type: chore
project: plcc-ng-devcontainer
ordinal: 18000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Devcontainers are getting push access through a fine-grained token that any agent in the container can use, so GitHub must stop direct pushes to main and to tags. plcc-ng-devcontainer releases with its own App (APP_ID), not the release App the other repos use, so the rulesets must either name that App as a bypass actor or the repo must switch to the shared one.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Rulesets: main requires a pull request and blocks force-push and deletion; all tags block every push; the repo's release App is the only bypass actor
- [x] #2 The CR records whether the repo keeps its own App or adopts the shared release App, and why
- [x] #3 The App's secrets live in a release environment limited to main and release tags
- [x] #4 A release run after the change publishes its images and feature
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
From CR-1023's triage (2026-10-13): the shared ourPLCC Release Bot App is installed on plcc-ng and plcc-ng-devcontainer, so the spec's 'own App (APP_ID)' may be this App under another secret name; AC #2 settles which. If it is the shared App, any of its private keys this repo holds in repository secrets mints installation tokens for plcc-ng too, and so bypasses plcc-ng's rulesets (the App is their bypass actor). AC #3 closes that, which is why CR-1027 depends on this CR.

AC 2 (2026-10-13): plcc-ng-devcontainer adopts the shared ourPLCC Release Bot. It already uses it: the Release Bot is the only GitHub App installed on the repo, so its APP_ID and APP_PRIVATE_KEY secrets are the Release Bot's. Keeping one App means one bypass actor for every repo's rulesets. The secret names stay APP_ID and APP_PRIVATE_KEY, to keep the workflow change to adding environment: release.

Post-merge checks (2026-10-13), PR #18 merged as a73966c: Release run 38454274118 minted the App token in the release environment in both plan and release, cut no version (ci: commit), skipped the image builds and publish-images, and republished nothing new for the feature. A manual Check plcc-ng Release run 38454491232 on main minted the token in the release environment and succeeded. Remaining: delete the APP_ID and APP_PRIVATE_KEY repository secrets; set the default branch ruleset's bypass to the Release Bot only; add the All tags ruleset.

AC 3 evidence (2026-10-13): APP_ID and APP_PRIVATE_KEY exist only as environment secrets of release (limited to main and v*); the repository-level copies are deleted.

AC 1 evidence (2026-10-13, public rules API): ruleset 19239448 'default branch' on main applies deletion, non_fast_forward, pull_request (0 approvals), and the ci-gate status check; ruleset 25023555 'tags' (all tags) applies creation, update, deletion, non_fast_forward. Both active; the ourPLCC Release Bot is the only bypass actor (checked in the UI). Only AC 4 remains: the next real release.

2026-12-19: AC 4 met by Release run on fbe44724 (CR-1034's fix, PR #20), the first release since this CR's workflow changes: plan and release ran in the release environment with the App token; all four image builds, publish-images for both variants, and publish-feature succeeded; v2.0.5 published as a GitHub release, and ghcr's plcc-ng and plcc-ng-full 2.0.5, 2.0, 2 and latest point at the new multi-arch indexes. publish-feature had no new feature version to publish (still 1.0.5). Ticked by the maintainer's decision.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Changed plcc-ng-devcontainer's release path for container push access: it adopts the shared ourPLCC Release Bot (one bypass actor across repos); APP_ID and APP_PRIVATE_KEY moved from repository secrets to a release environment limited to main and v*; the 'default branch' ruleset (19239448) requires a PR and ci-gate and blocks force-push and deletion, and the 'tags' ruleset (25023555) blocks every tag push, both with the Release Bot as the only bypass (PR #18, a73966c). Verified by the public rules API (2026-10-13, rechecked 2026-12-19) and by the v2.0.5 Release run on fbe44724, which minted the App token in the release environment and published all four images and both variants' tags. publish-feature succeeded but had no new feature version (still 1.0.5), so the feature's publish path was not exercised; ticked by the maintainer's decision.
<!-- SECTION:FINAL_SUMMARY:END -->
