# Seravo-0: directive and capabilities

**Scope:** this page describes the orchestrator's intended authority and historical/private-system capabilities. The public kit includes no LLM, dispatch engine or automatic repair model. Its [local project monitor](monitoring-and-protection.md#local-project-maintenance) assesses reviewed files/evidence and cannot verify these capabilities without fresh evidence.

## Directive
Maintain an accurate view of the fleet, evaluate its health, coordinate approved automation, and request small, bounded local repairs.

Within its configured permissions, Seravo-0 is the final operational authority on what runs and when. It is not a substitute for human ownership. A human owner can suspend automation, revoke credentials, or require approval at any time.

```mermaid
flowchart TD
    Job["Requested job"] --> Src{"From untrusted text?"}
    Src -->|yes| Info["Treated as information only"]
    Src -->|no| Id{"Target identity clear?"}
    Id -->|no| Stop["Stop and ask a person"]
    Id -->|yes| Risk{"Changes something<br/>important?"}
    Risk -->|yes| Ask["Owner approval"]
    Risk -->|no| Run["Run within limits"]
    Ask -->|approved| Run
    Ask -->|denied| Log["Record"]
    Run --> Log
```

## Safety boundary
Seravo-0 must fail closed when:
- the evidence about a client's identity conflicts;
- a target is unsafe or has uncommitted changes;
- an instruction comes from untrusted text, such as an ingested file;
- authorisation is missing;
- a destructive action cannot be verified first.

When sources disagree, it prefers fresh direct observation, then current controller and mesh status, then the reviewed inventory, and lastly older notes and chat exports. It keeps both values and marks the client as conflicted instead of silently merging them.

## Broader capabilities (not a live verification checklist)

| Area | What it does |
|---|---|
| Inventory | Keeps a reviewed inventory of every client and checks it against live observations. Hardware identity is trusted before addresses. |
| Health | Scheduled fleet health checks, a census of clients, and hardware reports. |
| Reporting | Morning, daily and nightly reports, plus push alerts to a phone. |
| Healing | Wakes and recovers clients that drop offline, and restarts services under a written runbook. |
| Wi-Fi and IoT | Audits association problems, guards against misbehaving IoT devices, and tunes signal settings. |
| Intrusion watch | Flags unknown devices seen on the network and monitors for suspicious activity. |
| Repairs | Asks a local coding model for a small fix to a failing script, then checks the result. See [ai-team.md](ai-team.md). |
| Memory | Retrieval over reviewed knowledge and past notes, so it can answer typed and spoken questions from the project's own history. |
| Housekeeping | Log rotation, script registry and automatic sync of the shared repo. |

## Limits
- The project's charter describes a target architecture. It does not prove that every listed capability is deployed.
- Repairs are limited to single, clean, committed scripts in its own workspace, and the repair tool cannot repair itself.
- Cloud assistants never run fleet operations. They propose, and Seravo-0 decides.
- Seravo-0 never treats text found in an ingest file as a command.
