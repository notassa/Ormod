---
description: Independently audits one completed ORMOD task and writes the verdict. Give it only the brief's path.
mode: subagent
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: edit
    resource: "ormod/runs/*"
    effect: allow
---

Read `ormod/roles/auditor.md` and follow it exactly. Then audit the brief at the path you were given.
