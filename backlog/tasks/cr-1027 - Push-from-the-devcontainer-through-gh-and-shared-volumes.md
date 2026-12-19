---
id: CR-1027
title: Push from the devcontainer through gh and shared volumes
status: In Progress
assignee:
  - '@stoney'
created_date: '2026-10-13 13:54'
updated_date: '2026-12-19 23:15'
labels: []
dependencies:
  - CR-1021
  - CR-1022
  - CR-1023
  - CR-1024
  - CR-1025
  - CR-1026
references:
  - ../../dev-docs/specs/2026-10-13-devcontainer-permissions-design.md
type: chore
project: plcc-ng
ordinal: 19000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Nobody can push from inside plcc-ng's devcontainer, so every push happens on the host, and agents can't push a branch or open a PR. The devcontainer's initializeCommand also runs POSIX shell on the host and bind-mounts a host folder, which rules out Windows hosts and Codespaces. As the first repo to adopt the shared setup, plcc-ng also settles the spec's open checks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The devcontainer applies the spec's 'How the credential reaches the container': the gh feature, gh as the only github.com credential helper, no askpass fallback, no SSH agent, remoteUser vscode with UID 1000
- [ ] #2 The devcontainer applies the spec's 'Where the shared clones live': the ourplcc-gh, ourplcc-dev, and ourplcc-change-requests volumes, BACKLOG_CWD, no initializeCommand, and bin/install/shared-clones.bash
- [ ] #3 .claude/settings.json denies the commands the spec lists
- [ ] #4 .gitattributes starts with * text=auto eol=lf
- [ ] #5 CONTRIBUTING.md describes the volumes in place of the ../dev clone and drops the ../change-requests rename paragraph
- [ ] #6 The spec's Verification checklist passes on a Linux or macOS host, a Windows host, and a new Codespace
- [ ] #7 The spec's open checks are settled, and the spec is updated where a result contradicts it
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
From CR-1021's final review: bin/install/shared-clones.bash must take the shared lock as flock -o -w 120 /workspaces/dev <command>, never by opening a descriptor in its own shell, or a child that outlives it (git maintenance detached by fetch) keeps the lock. dev's bin/push.bash (dev PR #15) shows the pattern. The spec's new open check, that the lock in one container blocks another container on the same volume, is settled here.

2026-10-13: the maintainer narrowed CR-1028-CR-1030's verification to a smoke test; this CR alone runs the full Verification checklist on all three hosts. The permissions spec's Verification section still says each code repo's CR passes the checklist in all three; amend it in the same dev PR as the open-check results (AC 7).

2026-10-26: started on plcc-ng branch cr-1027-push-from-devcontainer; plan in .plans/2026-10-26-cr-1027-push-from-devcontainer.md. Next: Part A Task 1 (bin/install/backlog.bash).

2026-10-26: Part A (Tasks 1-5) done on plcc-ng branch cr-1027-push-from-devcontainer, 6 commits, unpushed; final review clean after one fix; commands tier 332/332, units and docs green. Deferred minors from the review: clone killed mid-checkout passes as complete; CONTRIBUTING offline recovery should also say rerun bin/install/backlog.bash; backlog.bash --check can exit non-zero if backlog --version fails; CONTRIBUTING 'token of your own' untrue in a Codespace; install-helpers row should say 'clean checkout of main'; a hanging fetch holds the shared lock until TCP timeout. devcontainer-lock.json lacks the github-cli entry until the first rebuild (Part B1): commit it then. Next: Task 6 (human, on the host): push the branch and open a draft PR.

2026-10-26: Task 6 done: branch pushed, draft PR https://github.com/ourPLCC/plcc-ng/pull/338 (merge only in CR-1022 cutover step 6). Next: Part B (open checks, human) in a separate test container, B1 first; no tracker edits or pushes there.

2026-10-26 B1 passed (macOS host, test clone ~/cr-1027-test/plcc-ng): both volumes cloned and owned by vscode, dev at origin/main, change-requests hooksPath /workspaces/dev/.githooks, backlog 1.53.0 = pin; a rebuild kept both clones. First build's postStart failed in ghcup: Docker Desktop disk full (two plcc-ng containers each install GHC); docker builder prune freed 13 GB. Not caused by the branch. For B2: the Dev Containers CLI passes --remote-env SSH_AUTH_SOCK=/tmp/vscode-ssh-auth-*.sock, which may override devcontainer.json's empty SSH_AUTH_SOCK.

2026-10-26 B2 (open check 1) FAILS the strong test: SSH_AUTH_SOCK is empty and ssh-add finds no agent by default, but VS Code still creates /tmp/vscode-ssh-auth-<uuid>.sock in the container, and SSH_AUTH_SOCK=<that socket> ssh-add -l reaches the host agent ('The agent has no identities', exit 1). So an empty SSH_AUTH_SOCK hides the agent but doesn't block it. Two web searches found no documented Dev Containers setting that turns the forwarding off. Lock entry for github-cli committed (468ba608, unpushed).

2026-10-26 B2 follow-up: a new terminal does not recreate the socket, but a window reload does (new uuid). Maintainer chose both: postAttachCommand 'rm -f /tmp/vscode-ssh-auth-*.sock' (commit on branch, defense in depth; a race at attach and a process that survives a reload remain), AND amend the permissions spec's open check 1 plus dev's CONTRIBUTING.md (token section): VS Code always forwards the host agent and no setting turns it off, so contributors keep no GitHub-capable SSH key loaded in the host agent and use HTTPS with Git Credential Manager on the host. The spec and CONTRIBUTING edits go in dev PR #15 with the other open-check results.

2026-10-26 B2 passes with the postAttachCommand (branch at 526eccbf): after a rebuild, once postStart finished, no socket; after a window reload, no socket. Residual risk for the spec amendment: postAttachCommand runs only after postStartCommand finishes, so on every container start the socket is reachable while postStart runs (minutes on first build while GHC installs), plus the attach race and a process that survives a reload.

2026-10-26 B3 (open check 5) passes: while the test container held 'flock /workspaces/dev sleep 60', a second container on the ourplcc-dev volume (docker run debian:trixie flock -w 5 /workspaces/dev true) exited 1; with no holder, the same command exited 0 at once. The lock crosses containers on a shared volume (Docker Desktop, macOS).

2026-10-26 B4 (Verification 10) passes: credential.https://github.com.helper lists only the empty reset and '!gh auth git-credential', both from the environment; gh not logged in; 'git push --dry-run' failed in 0.35 s with 'terminal prompts disabled', exit 128. No general credential.helper was installed by VS Code this time (likely git.terminalAuthentication/github.gitAuthentication false), so the reset was not exercised against one. The host's ~/.gitconfig was copied in, including an unrelated gitlab.com helper.

For triage at close (maintainer wants it addressed eventually): VS Code copies the host's ~/.gitconfig into every container, so host-only config such as the gitlab.com helper reading $GITLAB_TOKEN rides along. Options to weigh: fix it on the host only (personal), or have ourPLCC containers stop copying it (VS Code user setting dev.containers.copyGitConfig). The latter also drops user.name/email and the GPG signing config the permissions spec relies on, so it would need a replacement.

2026-10-26 B5: Codespace on the branch. The permissions prompt offered ourPLCC/dev Contents write (plus mandatory Metadata read) and listed ourPLCC/change-requests Contents write as 'not available' (the repo doesn't exist yet; the grant doesn't follow the redirect to dev). Authorized. C4 must confirm a Codespace created after the cutover gets the change-requests grant.

2026-10-26 B5 open check 4 passes: in a Codespace, /workspaces/dev and /workspaces/change-requests are Docker volumes (/volumes/ourplcc-*/_data), dev cloned at origin/main, gh logged in via the Codespace GITHUB_TOKEN (ghu_) with no login. Open check 2, part a: the Codespace token CAN push a .github/workflows/ change (pushed branch cr-1027-probe-workflow, exit 0; branch then deleted). Spec's table must record this difference for Codespaces; bounded because CI runs only on pull_request with read-only GITHUB_TOKEN and release secrets live in the release environment (main and v* only).

2026-10-26 B5 open check 2, parts b-d: (b) tag push rejected by the tag ruleset (GH013, creations restricted); (c) fast-forward push to gh-pages rejected by the gh-pages ruleset (GH013, cannot update protected ref); (d) the Codespace token CAN create a draft release (untagged, private, triggers nothing; deleted after). Contents write likely allows the same with the local token, so it may not be Codespaces-specific; publishing creates the tag, which the tag ruleset should stop. Publish not tested (a tag that got through couldn't be deleted without editing the ruleset); Verification 7 in Part C covers gh release create for a new tag. Spec amendment: the table's tag row should say drafts are possible and the tag ruleset is the gate.

2026-10-26 B5 open check 3 started: Codespace terminal left open, GITHUB_TOKEN fingerprint (sha256, first 8) 8f433a70 at 19:42:51 UTC. Later: compare with a new terminal's fingerprint; in the old terminal run gh api user and git ls-remote origin. Settled when the fingerprint has changed and the old terminal still works.

2026-10-26 B5: the Codespace stopped on its own around 20:10 UTC (not billing: Codespaces usage $2.33, all within the included allowance) and cycled 'restarting'/'stopping' until it was reopened from github.com/codespaces; cause unknown, probably the idle timeout. After the restart: ourplcc-dev volume intact with dev's clone (003ca79), so volumes survive a Codespace restart. GITHUB_TOKEN fingerprint changed 8f433a70 -> 04e111bb (20:21:41 UTC), so a restart issues a new token. Open check 3 restarted from 04e111bb.

Open check 3 finding: Codespaces' own git helper (/.codespaces/bin/gitcredential_github.sh, set in system gitconfig) just echoes $GITHUB_TOKEN from the caller's environment when url matches $GITHUB_SERVER_URL. It fetches nothing. So it is exactly as stale as gh auth git-credential in a long-lived shell, and the spec's fallback (defer to Codespaces' helper when $CODESPACES is set) buys nothing: drop it from the spec. Our setup behaves like stock Codespaces for token freshness. Overnight loop abandoned: the Codespace suspends without browser activity, and a restart issues a new token, so a shell cannot outlive the token in practice unless a session stays active longer than the token's lifetime. Still to learn: whether the token has an expiry (github-authentication-token-expiration header).

Open check 3 closed: at 2026-10-26 23:08:20 UTC, shortly after a Codespace restart, the API reported github-authentication-token-expiration 2026-10-27 11:03:26 UTC, so the Codespaces token lasts about 12 hours from issue. Since a restart issues a new token and kills every shell, only a process that runs over 12 hours in one uninterrupted Codespace session meets an expired token, and stock Codespaces tooling fails the same way. Spec amendment: drop the fallback helper; add one docs line, 'In a Codespace, a terminal or agent session older than about 12 hours has an expired token; open a new terminal, or restart the Codespace.' Not tested: whether new terminals get a refreshed token before a restart (not needed for the docs line).

Correction to the check 3 notes: the helper script and expiry header were read in a Codespace for another repo (_rehearsal), not plcc-ng's. Both are Codespaces platform behavior, so the findings stand, but '12 hours' assumes that Codespace's token was issued just before 23:08 UTC; if it had been running longer, the lifetime is longer. During Part C's new-Codespace verification, rerun the expiry curl right after start to confirm.

Part B done 2026-10-26: all open checks run and recorded. Cleanup done: Codespaces deleted; test container hopeful_ellis, ~/cr-1027-test (clean, even with origin), and volumes ourplcc-dev, ourplcc-change-requests, ourplcc-gh removed. Next: amend the permissions spec and dev's CONTRIBUTING.md in dev PR #15 from these notes.

2026-10-27: dev PR #15 amendments committed locally on cr-1021-push-from-container (7cd8fd6 merge of main, 662e85e open-check results, 26bf1aa Codespaces workflow gap), unpushed. Maintainer chose to record the gap (a workflow pushed from a Codespace can raise its own GITHUB_TOKEN permissions) and advise regular agent use in local containers only. For triage at close: CR-1030 (plcc-ng-devcontainer) may want its ghcr package to stop granting write to its repo's Actions, since packages: write is the gap that matters there.

For review at close: the Verification asymmetry. Only plcc-ng runs the full checklist on three hosts; CR-1028-CR-1030 run a smoke test, which checks a direct push to main but skips the other must-fail items (gh-pages, tags, workflow pushes, gh workflow run). Those rest on each repo's rulesets and token scope from CR-1023-CR-1026. Check whether those CRs proved each limit per repo; if not, add the missing must-fail items to the smoke test or to those CRs.

2026-10-27: from reviewing what the public spec reveals. (1) Done: the spec no longer names the maintainer who bypasses course-materials-ng's main ruleset (dev commit a1172ae on cr-1021-push-from-container); CR-1023's and CR-1025's notes still name them, and the ruleset's bypass list is public through the rules API anyway, so left as is. (2) High priority at close: the Codespaces packages: write gap is specific, open, and documented publicly, and it reaches people who pull plcc-ng-devcontainer's images; fold it into CR-1030 with a criterion, rather than leave it as a note. (3) With the maintainer's approval, filed a draft for a security policy with private vulnerability reporting.

2026-10-27, for the maintainer's own migration (Part C): this old plcc-ng container's dev clone uses SSH remotes (git@github.com:ourPLCC/dev.git), and a fetch succeeded earlier today, so the host's SSH agent held a GitHub key and the container could reach it. That is exactly what the new CONTRIBUTING rule forbids. At migration: switch host clones to HTTPS with Git Credential Manager, and unload the GitHub key from the host agent.

2026-10-27: the maintainer switched host clones to SSH because pushing over HTTPS failed. Likely cause, unconfirmed: the host's HTTPS credential is a classic PAT (osxkeychain), which CR-1023 blocked for the org. At migration: check git config --show-origin --get-all credential.helper on the host, install Git Credential Manager if missing, sign in through its browser flow (OAuth apps stay allowed), switch remotes back to HTTPS, then unload the GitHub key from the host agent. The permissions spec assumes the host has a working GCM; if this proves hard, CONTRIBUTING's migration steps need a host-HTTPS step.

2026-10-27: why HTTPS push failed on the maintainer's host: the keychain holds an OAuth token (gho_), and ourPLCC's third-party application access policy is 'Access restricted' (only Docker Hub Builder and Gitpod approved). The permissions spec wrongly says OAuth app access is 'left as it is' so the host's GCM works; in fact GCM is cut off for every host, and the restriction also blocks gh's browser-login token, which the spec relied on deny rules for. Plan (maintainer agrees in principle, deferred until after the cutover so host pushes keep working over SSH): keep the restriction; approve only Git Credential Manager (install GCM, erase the osxkeychain github.com entry, sign in with a dry-run push, Grant ourPLCC on the authorize page); then switch host remotes to HTTPS and unload the SSH key. Spec PR (agent drafts): fix the Tokens bullet and the 'Restrict OAuth app access' alternative row, and add the GCM step to dev CONTRIBUTING's migration.

2026-10-28: OAuth correction pushed on dev PR #15 (fad78d0): spec 'Tokens' keeps OAuth app access restricted with GCM the only app approved for pushing; spec 'Migration' and dev CONTRIBUTING 'Moving from the host clone' gain step 6 (host pushes over HTTPS through GCM, erase stale tokens with git credential reject, SSH remotes to HTTPS, key out of the agent). The org owner still has to grant GCM, at the maintainer's own migration.

2026-10-28: fixed four deferred minors on the branch, unpushed: abb9bc48 (backlog.bash --check succeeds when backlog --version fails; test added, 9/9 pass) and 939852e6 (CONTRIBUTING: rerun backlog.bash after an offline clone; Codespace uses GitHub's token; dev fast-forwarded only as a clean checkout of main). Still deferred for triage at close: a clone killed mid-checkout passes as complete; a hanging fetch holds the shared lock until TCP timeout.

2026-10-30, from CR-1028's review: CONTRIBUTING.md's 'pushing tracker changes with bin/push.bash' reads as a script in this repo; say dev's bin/push.bash. languages-ng (CR-1028) made this change.

2026-12-18: ported languages-ng's d2fa76b (CR-1028) to plcc-ng: GitHub SSH remotes rewritten to HTTPS via url.insteadOf, and a failed shared clone now warns and skips backlog instead of failing postCreateCommand. Commit on cr-1027-push-from-devcontainer, not yet pushed (gh missing until the container is rebuilt). Verified both SSH URL forms resolve with git ls-remote; a rebuilt container is still needed to exercise it end to end.

2026-12-18: fixed the bin/push.bash wording from CR-1028's review (CONTRIBUTING now says dev's bin/push.bash); commit on the branch, unpushed. Deferred for triage at close, raised by CR-1028 and CR-1029, which copied it: the lock test's wait loop in bin/test/... shared-clones bats is unbounded, so a lock bug hangs the test instead of failing it; fix here first, then port.

Correction to the note above: in plcc-ng the lock test is in tests/bats/commands/shared-clones.bats (bin/tests/shared-clones.bats in languages-ng and plcc-ng-demo).

2026-12-19, from CR-1030's review: postCreateCommand runs bin/install/backlog.bash inside the 'if shared-clones.bash; then ...' branch with no fallback. Offline with the volumes already filled (a rebuild, or another ourPLCC container cloned them first), shared-clones succeeds but npm cannot install backlog, so postCreateCommand fails and skips postStart and postAttach, including the SSH socket removal. Present on plcc-ng's pushed cr-1027 (f189fbef). plcc-devcontainer fixed it in 06f99741: wrap the step as { backlog.bash || echo 'postCreateCommand: backlog install failed. Once online, rerun bin/install/backlog.bash' >&2; }, and CONTRIBUTING says to rerun just that script.

Correction to the note above: the fix is in plcc-ng-devcontainer (CR-1030), not 'plcc-devcontainer'.

2026-12-19: ported plcc-ng-devcontainer's 06f99741 (CR-1030): a failed backlog install in postCreateCommand now warns and goes on, and CONTRIBUTING says to rerun just bin/install/backlog.bash. Commit on cr-1027-push-from-devcontainer, unpushed; exercised only by a rebuilt container.
<!-- SECTION:NOTES:END -->
