---
id: CR-1032
title: TYPE1 rejects recursive letrec in the type checker
status: To Do
assignee:
  - '@StoneyJackson'
created_date: '2026-12-18 19:25'
labels: []
dependencies: []
references:
  - 'https://github.com/ourPLCC/languages-ng/issues/23'
  - >-
    ../../../languages-ng/dev-docs/specs/2026-11-10-type1-letrec-recursion-design.md
type: fix
project: languages-ng
ordinal: 24000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
A TYPE1 letrec whose right-hand side refers to its own name, or to a name bound later in the same letrec, fails type checking with 'no type binding for ...' before it runs, in all three targets. So TYPE1 cannot type-check recursion through letrec, the construct's whole purpose. Reported as GitHub issue ourPLCC/languages-ng#23.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A self-recursive letrec proc (fact) type-checks and evaluates in TYPE1's Python, Java, and JavaScript targets
- [ ] #2 Mutually recursive letrec procs (even/odd) type-check and evaluate in all three targets
- [ ] #3 The suite covers both cases for every target
<!-- AC:END -->
