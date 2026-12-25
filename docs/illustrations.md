# All the diagrams

Each picture lives on the page that explains it, so nothing is shown twice. This page lists them, then shows the few that have no other home. They describe the design by role and are not live evidence.

**Reading the lines:** a blue cable is a real network cable, green waves are Wi-Fi, a purple line with a lock is an encrypted mesh link, a grey arrow is information, and dots mean backup or planned.

| Picture | Where it is explained |
|---|---|
| The fleet and its connections | [Title page](../README.md#meet-the-fleet) |
| From an alert to a decision | [Title page](../README.md#when-something-happens) |
| A spoken question | [Title page](../README.md#ask-it-a-question) |
| The notification stream | [Title page](../README.md#see-it-live) |
| The long-term design | [Architecture](architecture.md#the-long-term-design) |
| At home and away | [Mesh and updates](mesh-and-updates.md#the-idea-in-one-picture) |
| How each machine is checked | [Polling](polling.md) |
| From network data to an alert | [Controller integration](controller-integration.md) |
| The path of a message | [Alerts](ntfy-alerts.md#the-path-of-a-message) |
| Phone commands and the review page | [Command bridge](command-bridge.md) |
| Small repairs, then a person | [Monitoring and protection](monitoring-and-protection.md#self-healing-and-optimisation) |
| What an approval looks like on the phone | [Alerts](ntfy-alerts.md#what-an-approval-looks-like) |
| Reconnecting a device by voice | [Jenny](jenny.md#reconnect-a-device) |
| Switching a light by voice | [Jenny](jenny.md#switch-the-lights) |
| Jenny asks "Which one?" | [Jenny](jenny.md) |
| One question to Jenny | [Jenny](jenny.md) |
| Which model answers | [AI team](ai-team.md) |
| Several small models sharing the work | [AI swarm](ai-swarm.md) |
| From a saved chat to an answer | [Workflow](workflow.md) |
| How code reaches the laptops | [Program logic](program-logic.md) |
| Access tiers | [Network roles](network-roles.md) |
| Adding a machine | [Safe enrolment](safe-client-enrollment.md) |
| Software by machine | [Stack](stack.md) |
| Public feed checks | [Public status](public-status.md) |
| Private and public notes | [Two-tier documentation](private-public-docs.md) |
| Four ways to ask an AI assistant | [Starter kit](../starter-kit/README.md#let-an-ai-assistant-help) |
| Planned additions | [Future integrations](future-integrations.md#overview) |
| The novel | [The novel and Seravo-0](novel-and-seravo.md) |

The pictures are drawn by [build.py](diagrams/build.py). Yes-or-no logic stays as plain boxes, because a decision does not look like a device.

## Wi-Fi only when the cable fails

Two wired machines keep Wi-Fi off and use it only as a backup. This was tested by simulation; a real cable pull is still to be done.

![Cable working: Wi-Fi off. Cable lost: Wi-Fi on](diagrams/cable-first.svg)

## One reviewed copy, every laptop

Every adopted Linux laptop receives the same scripts, jobs and prompts. An alert is sent only when a machine's result changes.

![A reviewed repository is copied to every laptop every 30 minutes](diagrams/fleet-sync.svg)

## How urgent is it?

```mermaid
flowchart LR
    E["Event"] --> K{"What kind?"}
    K -- "Client joins or leaves (LAN/WLAN)" --> P3["Priority 3<br/>default info"]
    K -- "Unknown device, node offline,<br/>healing failed" --> P4["Priority 4<br/>high"]
    K -- "Uplink dropped, traffic failed over" --> P5a["Priority 5<br/>urgent: says failed over"]
    K -- "All uplinks down" --> P5b["Priority 5<br/>urgent: says ALL UPLINKS DOWN"]
    K -- "Test, weak-signal reconnect" --> P2["Priority 2<br/>low"]
```

## When the network repairs itself

Each of these only practises by default. In the private deployment the signal optimiser and IoT guard are switched on. The healer wakes only machines marked for it.

```mermaid
flowchart TB
    subgraph Wifi["Weak Wi-Fi clients: signal optimiser"]
        W1["Find clients below the weak-signal threshold"] --> W2{"Weak for how long?"}
        W2 -- "15 min" --> W3["Reconnect once, so it can pick a stronger access point"]
        W2 -- "30 min" --> W4["Reconnect again"]
        W2 -- "60 min" --> W5["Last reconnect, then mark as settled"]
    end
    subgraph Iot["IoT segment: IoT guard"]
        I1["Patrol the IoT segment"] --> I2{"Absent, or holding a<br/>link-local address?"}
        I2 -- yes --> I3["Reconnect, then audit the address reservation"]
        I3 --> I4["Push: absent, failed or rejoined (with delay)"]
    end
    subgraph Fleet["Fleet nodes: healer"]
        F1["Read mesh peer list"] --> F2{"Critical node down?"}
        F2 -- yes --> F3["Resolve by hardware identity"]
        F3 --> F4["Wake-on-LAN (LAN, then relay)"]
        F4 --> F5["Cooldown, so one failure is one alert"]
    end
```

## Keeping passwords out

```mermaid
flowchart LR
    Script["Script needing a login"] --> Loader["Credential loader"]
    Loader --> Env[("Locked file outside the repository<br/>owner-only permissions")]
    Import["Importing a new script"] --> Scan{"Embedded password,<br/>token or RDP login?"}
    Scan -- yes --> Quar["Quarantine: never committed"]
    Scan -- no --> Cat["Catalog"]
    New["Adopting a new node"] --> Pin["Verify SSH host-key fingerprint independently"]
    Pin --> Ok["Adopt"]
    Ctrl["Controller with a self-signed certificate"] --> CA["Trust its certificate explicitly<br/>(TLS checking stays on)"]
```
