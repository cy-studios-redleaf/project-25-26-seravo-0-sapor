# Seravo-0: directive and capabilities

**Scope:** this page describes the orchestrator's intended authority and historical/private-system capabilities. The public kit includes no dispatch engine or automatic repair model, and you bring your own AI models if you want the optional [swarm](ai-swarm.md). Its [local project monitor](monitoring-and-protection.md#local-project-maintenance) assesses reviewed files/evidence and cannot verify these capabilities without fresh evidence.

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

## Seravo-0/2: a second pair of hands

**Seravo-0/2** is a second local model, running on the Windows hub. It has the same rules and the same authority as Seravo-0. The "/2" says where the work is done, not who is in charge.

**Why it exists.** Seravo-0 lives on a laptop with no graphics card. That laptop also runs every monitor, alert and archive job, all day. Reading is the slow part: it gets through about 16 tokens a second, so a few pages of notes take minutes. While it reads, other questions wait, and reviews used to run out of time. The Windows hub has a small graphics card and reads 30 to 100 times faster.

| Work | Who does it | Why |
|---|---|---|
| Watching the network, sending alerts, keeping records | The orchestrator's scripts | Must always run, and needs no AI |
| Looking into an alert when you press **Agent** | Seravo-0/2 | Reads the alert and fresh evidence quickly |
| Questions about the fleet, typed or spoken | Seravo-0/2 | Each answer comes with pages of notes to read |
| Summaries of saved chats | Seravo-0/2 first, then Seravo-0 | Long text |
| Short or unhurried reviews | Either | Reading speed matters less |

**What it gives Seravo-0.** The orchestrator stays free to keep watch, and answers arrive in seconds instead of minutes. In the 30 days to 25 December 2026, Seravo-0/2 completed 849 of its 1,095 read-only checks. Seravo-0's own model completed 9 of 60.

**What it does not change.** It can look and advise, but it cannot approve its own proposal, repair anything or take more authority. The orchestrator still queues, runs and records every check.

**Limits**
- The graphics card has 4 GB of memory, so it suits one small model and one job at a time. A long job can still delay a question. Putting spoken questions first is [in progress](roadmap.md#in-progress).
- If the hub is off, monitoring and alerts continue. Saved-chat summaries move to the slower model. Typed fleet questions can be sent to Seravo-0 by choice, and take much longer. Spoken questions get a small backup model that cannot see the fleet notes. Checks started with **Agent** fail and stay with a person.
- If the orchestrator is off, Seravo-0/2 does not take over. That is planned, not built.
- It is not [Seravo-1](future-integrations.md#seravo-1-a-second-llm), a planned model with a different job.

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
