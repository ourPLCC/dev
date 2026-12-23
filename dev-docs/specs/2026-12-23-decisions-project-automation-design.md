# Keeping the ourPLCC Decisions project complete — design

Date: 2026-12-23

## Problem

The leads track their decisions on the GitHub project
[ourPLCC Decisions](https://github.com/orgs/ourPLCC/projects/2), adopted in
[ourPLCC/plcc-ng#349](https://github.com/ourPLCC/plcc-ng/issues/349). The
project's **Needs approval** view is the leads' meeting agenda, so it is only
useful if every open issue in the org's active repos is on it.

GitHub lets the project have one built-in auto-add rule, and it covers only
plcc-ng. Issues in every other repo have to be added by hand, and anything
nobody adds never reaches the agenda.

This design adds a scheduled job that puts every open issue in the org's
active repos on the project, a way to exempt issues that need no decision, and
checks that tell someone when the job or its setup has gone wrong.

## Goals

- Every open issue in a covered repo is on the project within about an hour of
  being filed.
- Issues that need no decision can be kept off the agenda by a label on the
  issue.
- Which repos are covered follows from each repo's own settings, so adding or
  retiring a repo needs no change to the job.
- Someone hears about it when the job fails, finds a problem, or stops running.

## Non-goals

- Changing how the leads decide. The labels, views, and meaning of `approved`
  are #349's.
- Adding pull requests, closed issues, or GitHub Discussions automatically.
- Removing items from the project, ever.
- The org-wide "how we decide and track work" document for contributors. It is
  planned separately; this design adds only the rules the automation needs
  (see "Docs").
- Deciding the fate of the legacy repos and their open issues. A separate
  archive proposal to the leads will do that.

## Anti-goals

- The job must not be able to edit issues. Issue text is the main channel for
  prompt injection, and the job runs unattended; it may read issues and write
  only to the project.
- No per-repo setup that someone has to remember when a repo is created.
- No list of repos to maintain inside a workflow file: workflow files can be
  changed only by a push from a maintainer's host.

## Decisions

### Which repos

The job covers **every non-archived repo in the org that has issues turned
on**. There is no list. To take a repo off the project, archive it or turn off
its issues.

As of 2026-12-23 that rule, applied after the setup below, covers plcc-ng,
languages-ng, course-materials-ng, plcc-ng-devcontainer, plcc-ng-demo, dev, the
legacy repos (plcc, languages, course-materials, plcc-in-gitpod,
plcc-intellij), and CCSCNE-2025, CCSCNE-2026, and Course-Template-2024. The
legacy repos are covered on purpose: while they are not archived, the org still
manages them. The last three have no open issues and are expected to be
archived.

- **Private repos are covered too.** None is active today (the only one,
  pithon.net, is archived). The project is public, but GitHub shows an item
  from a private repo only to people who can see that repo, so covering them
  exposes nothing; a dry run with a maintainer's token may simply not see
  them.
- **dev turns its issues on.** Issues about how the org works (process,
  tooling, the tracker, the org guide) are filed there, beside the documents
  they change. Issues about the project as a whole for users stay in plcc-ng.
- **change-requests turns its issues off.** It holds only data; a request to
  change how the tracker works is a request to change `dev`.

### Exempting an issue: `no-approval-needed`

An issue labeled `no-approval-needed` is exempt from the approval process. The
job still adds it to the project; the views hide it. **Needs approval** shows
open issues that have neither `approved` nor `no-approval-needed`. Removing the
label puts the issue back on the agenda with no action by the job.

Labels, not a project field, carry the decision, so the record stays on the
issue: it shows on the issue's timeline, survives the item being removed from
the project, and is searchable in every repo's issue list.

Labels belong to repos, so both `approved` and `no-approval-needed` must exist
in every covered repo. They are created once by hand in the repos that lack
them, and set as **org default labels** so every new repo starts with them. The
job checks that every covered repo has both (see "Health checks").

### What the job does each run

1. **Find issues to add** with one issue search:
   `org:ourPLCC is:issue is:open archived:false -project:ourPLCC/2`.
   The search applies the repo rule itself: archived repos are excluded and a
   repo with issues off has none. The job keeps no state and never reads the
   project's items to compare.
2. **Add each result to the project.** Adding an item that is already there
   changes nothing, so overlapping runs and the built-in plcc-ng rule cannot
   conflict.
3. **Run the health checks** below.
4. **Write the "last checked" line** to the project's short description. The
   job owns the whole short description and rewrites it each run as a
   fixed sentence (today's description) followed by the line:
   `Every ourPLCC issue that needs decisions, and whether the leads have
   approved it. How this works: see the README in Project details
   (https://github.com/orgs/ourPLCC/projects/2?pane=info). Last checked by
   ourPLCC Decisions bot: YYYY-MM-DD HH:MM UTC`. The short description is
   plain text and a URL in it is not clickable, so it names the panel in
   words, for anyone reading the description outside that panel, and gives
   the panel's URL to copy.
   The fixed sentence lives in the script, so a hand edit to the description
   is overwritten within the hour; change it in the script instead. It is
   written whenever the run gets this far, including when a health check
   found something.
5. **Exit nonzero if any health check found something**, after writing a plain
   summary of each finding to the run's summary page.

Verified read-only on 2026-12-23: the search returned 66 open issues in
non-archived repos, 24 of them not yet on the project, all from the legacy
repos. The first run will add those 24; see "First run".

### Health checks

| What goes wrong | How someone hears |
| --- | --- |
| The run fails (bad key, App uninstalled, permission removed, API change) | GitHub emails the person who last changed the workflow's `schedule` line |
| A covered repo lacks `approved` or `no-approval-needed` | the job fails on purpose with the finding in its summary, so the same email |
| An open issue from an archived repo is on the project | the same: search `org:ourPLCC is:issue is:open archived:true project:ourPLCC/2` |
| The job stops running (GitHub disables scheduled workflows in a public repo after 60 days without activity; Actions turned off) | the "last checked" line in the project's short description goes stale; whoever prepares a leads' meeting glances at it first (it is in the project's **Project details** panel, opened by the button left of the "…" menu at the top right, and on the org's project list, not on the board) |

The archived-repo check looks only at items on the project. Open issues in
repos archived before the project existed are not reported; on 2026-12-23
there were none in the public archived repos.

The failure emails reach only one person; GitHub cannot send them to a team.

### Cases the job does not handle, and the rules that cover them

- **Removing an item from the project.** The job adds it back within the hour;
  it cannot tell a deliberate removal from an item never added. Nobody needs
  to remove items: label `no-approval-needed`, close as completed or not
  planned, close as a duplicate, or transfer the issue instead. An accidental
  removal repairs itself, and the labels on the issue were never lost.
- **Archiving a repo.** Before archiving, close or transfer every open issue;
  an archived repo's issues cannot be changed. If the health check later finds
  one on the project: unarchive the repo, resolve the issue (by the archive
  decision's instructions if it gave any, otherwise by the leads, with the
  repo left unarchived until they decide), and archive it again. Do not just
  remove the item from the project.
- **Closed issues.** Only open issues are added. Issues closed before the job
  first saw them, typically within the hour they were filed, never reach the
  project. A reopened issue is open again and is added.
- **Pull requests.** Never added. A pull request from outside the team that
  needs a decision is added to the project by hand; `approved` works on pull
  requests too.

### First run

The first run adds the legacy repos' 24 open issues to **Needs approval**. They
are left there. **Needs approval** is grouped by repo, so they sit in five
groups of their own and the -ng groups are unchanged. The upcoming archive
proposal decides them as a group.

### Where it runs, how often, and with what credentials

- **Repo:** `dev`. Moving it later is a short chore because the job keeps no
  state: copy the workflow, give the new repo the secret, delete the old one.
- **Schedule:** hourly at minute 17 (`17 * * * *`), off the hour, when GitHub's
  scheduled runs are delayed least, plus a manual trigger (`workflow_dispatch`)
  so the agenda can be refreshed before a meeting.
- **GitHub's built-in plcc-ng auto-add rule stays on.** It adds plcc-ng issues
  at once; the job is the backstop.
- **Credentials:** a new GitHub App, **ourPLCC Decisions bot**, installed on
  all of the org's repos, with:
  - Organization permissions: Projects, read and write.
  - Repository permissions: Issues, read-only (Metadata, read-only, comes with
    it). Nothing else.
  The default `GITHUB_TOKEN` cannot write to an org project, and the existing
  release App is left alone so its key stays limited to releases. The App's ID
  and private key are **org secrets limited to `dev`**, so moving the job means
  changing which repo the secret is available to. The workflow mints an
  installation token for the whole org (`actions/create-github-app-token` with
  `owner: ourPLCC`).

### Code

- `bin/decisions.py` in `dev` does all of the above. Like `bin/check.py`, it
  uses only Python's standard library, and it is tested with `unittest` in
  `tests/`, which `dev`'s existing `check.yml` already runs.
- It reads its token from `GH_TOKEN` and has a dry-run mode that runs the
  read-only queries and prints what it would add and report, without writing
  anything, so it can be tried from a devcontainer with a maintainer's own
  token.
- `.github/workflows/decisions.yml` only mints the token and runs the script.
  Keeping the logic out of the workflow means changes to it go through ordinary
  pull requests from a devcontainer; only changes to the schedule or the
  credentials need a push from a maintainer's host.

### Docs

- **The org guide** (`CONTRIBUTING.md`, "Tracking work") says issues are opened
  "on the relevant code repo". It changes to say that issues about how the org
  works go to `dev`.
- **The project's README** on GitHub (in the project's **Project details** panel, opened by the button left of the "…" menu at the top right; empty
  as of 2026-12-23) gains: don't remove
  items from the project, change the issue instead; the meaning of
  `no-approval-needed`; adding an outside pull request by hand; and what the
  "last checked" line means and what to do when it is stale.
- **Archiving rule** — close or transfer every open issue before archiving, and
  the repair if one is missed — goes in the project's README too, until a
  document on retiring repos exists.

### One-time setup, by a maintainer in GitHub's web UI

The container cannot change settings, create Apps, or create labels, so these
are done by hand:

1. Create the App with the permissions above and install it on all
   repositories.
2. Store its ID and private key as org secrets available only to `dev`.
3. Create `approved` and `no-approval-needed` in every covered repo that lacks
   them, and add both to the org's default repository labels.
4. Turn on issues in `dev`; turn off issues in `change-requests`.
5. Change the **Needs approval** view's filter to exclude
   `no-approval-needed`.
6. Push `decisions.yml` from the host (the container cannot push workflow
   files).

## Approaches considered

- **A Python script in `dev`'s `bin/`, run by a short workflow (chosen).**
  Matches how `dev` already works, is unit-tested by existing CI, can be dry-run
  from a container, and keeps most future changes out of the workflow file.
- **Everything inline in the workflow as `gh` commands.** Least code, but
  untestable, and every change would need a host push.
- **Ready-made actions.** `actions/add-to-project` reacts to events in its own
  repo, so it needs a workflow in every repo, the per-repo setup this design
  avoids. Third-party sync actions would run unvetted code holding the App's
  key.

Also considered and rejected for the parts of the design:

- **An explicit list of repos, or a repo topic to opt in.** A list in the
  workflow needs a host push to change; with the legacy repos covered, the
  plain rule gives the intended set with no marker.
- **Opt-in by a `proposal` label.** Outside contributors cannot label issues,
  so their requests would never reach the agenda; opt-out fails visibly
  instead.
- **A project field instead of labels.** No per-repo setup, but the decision
  would live on the project rather than the issue, be lost if the item is
  removed, be unsearchable outside the project, and leave a thinner history.
- **Extending the release App, or a personal token.** The first widens the
  release key; the second expires within 90 days, acts as a person, and
  breaks the rule that a maintainer's token is used only by them.
- **Hosting in plcc-ng or change-requests** to stay clear of the 60-day rule.
  Both are busier, but org process belongs in `dev`, and the "last checked"
  line catches a stopped job.
- **Having the job open an issue for its findings, or create missing labels.**
  Either needs write access to issues, which the anti-goals rule out.

## Left to the builder

- Whether the script talks to the API directly with `urllib` or through the
  `gh` CLI preinstalled on GitHub's runners, provided tests need no network.
- How to batch the add mutations and page through search results.
- The exact wording of the run summary and of the README additions.
- Whether the workflow sets a `concurrency` group (adds are idempotent, so it
  is optional).
