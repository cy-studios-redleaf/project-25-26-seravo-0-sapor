# Project 25/26 Seravo-0 / Sapor

> **Who will save us in our final hour?**

Most home networks are watched by nobody. Gadgets come and go, a laptop quietly stops backing up, the internet drops at 2 a.m., and you find out when something you need is already broken.

This project puts a local AI, called **Seravo-0**, on watch. It checks the machines, tells one person's phone when something changes, and answers questions out loud. A person makes the decisions that matter.

**Try the idea now.** One command shows a pretend fleet having a bad night. It needs Python 3.9 or newer, and it never touches your network:

```sh
git clone https://github.com/cy-studios-redleaf/project-25-26-seravo-0-sapor.git
cd project-25-26-seravo-0-sapor/starter-kit
python3 demo.py
```

Like it? Fill in [one spreadsheet](starter-kit/README.md#set-it-up-for-real) and watch your own machines.

## Meet the fleet

It is built from ordinary equipment: reconditioned laptops, a Windows machine, a phone and a tablet. Two machines stay on cable because everything else depends on them. The rest use Wi-Fi.

![The machines and how they connect: two on network cable, the rest on Wi-Fi](docs/diagrams/fleet-today.svg)

The **orchestrator** is a laptop with its lid shut. It keeps watch, sends the alerts and holds the notes. The **Windows hub** has the graphics card, so it does the listening and runs **Seravo-0/2**, a second model that takes the long reading off the orchestrator. [Who does what](docs/fleet-clients.md) · [The same fleet away from home](docs/mesh-and-updates.md)

## When something happens

Suppose a laptop drops off the network at night. You get one message, not one every five minutes. If it happens again, it joins the same item.

![From an alert to a decision: agent, not relevant, or later](docs/diagrams/alert-to-decision.svg)

The phone offers three choices. **Agent** asks a local model to look into it, **not relevant** closes it, and **later** keeps it waiting. The model may look but not repair, and anything it is unsure about comes back to a person. [See the phone screens](docs/ntfy-alerts.md#what-an-approval-looks-like) · [How alerts work](docs/ntfy-alerts.md) · [How decisions are made](docs/command-bridge.md)

## Ask it a question

Say the wake phrase and ask **Jenny**. She repeats your question, tells you how long the answer will take, then speaks it. It is all worked out on machines in the house, from live checks and reviewed notes.

![A spoken question, with a backup model](docs/diagrams/spoken-question.svg)

[Meet Jenny](docs/jenny.md). She can still be wrong, and the backup model knows nothing about the fleet. [Why there are two models](docs/seravo-0.md#seravo-02-a-second-pair-of-hands)

## See it live

[![fleet nodes](https://img.shields.io/endpoint?url=https%3A%2F%2Fcy-studios-redleaf.github.io%2Fproject-25-26-seravo-0-sapor%2Fbadge-nodes.json&cacheSeconds=300)](https://cy-studios-redleaf.github.io/project-25-26-seravo-0-sapor/) [![masked notifications](https://img.shields.io/endpoint?url=https%3A%2F%2Fcy-studios-redleaf.github.io%2Fproject-25-26-seravo-0-sapor%2Fbadge-feed.json&cacheSeconds=300)](https://cy-studios-redleaf.github.io/project-25-26-seravo-0-sapor/)

[![Latest role-masked notifications, refreshed automatically](docs/feed.svg)](https://cy-studios-redleaf.github.io/project-25-26-seravo-0-sapor/)

This is a copy of what the owner's phone receives, with every name and address replaced by a role. [**Open the live stream**](https://cy-studios-redleaf.github.io/project-25-26-seravo-0-sapor/) · [feed data (JSON)](https://cy-studios-redleaf.github.io/project-25-26-seravo-0-sapor/status.json) · [privacy rules](docs/public-status.md)

![How a notification reaches the phone and the public page](docs/diagrams/notification-stream.svg)

It updates at most once an hour, and only while the publisher is running, so check the age on each item.

## Build your own

The [starter kit](starter-kit/README.md) is the part you can run today. It is plain Python with nothing to install.

| | |
|---|---|
| **See it work** | `python3 demo.py` plays one night in about 20 seconds |
| **Describe your machines** | Fill in [fleet-workbook.xlsx](starter-kit/fleet-workbook.xlsx), in Excel or LibreOffice |
| **Make it real** | `python3 workbook.py build my-fleet.xlsx` writes the settings for you |
| **Put your own AI models to work** | `python3 swarm.py demo` shows how [several modest machines share the thinking](docs/ai-swarm.md) |
| **Get help from any AI** | `python3 workbook.py send my-fleet.xlsx --to clipboard` hands it over: use [a web chat, VS Code or a model on your own computer](starter-kit/README.md#let-an-ai-assistant-help), with the addresses left out |
| **Keep the answers** | [Ctrl+S in your browser](starter-kit/README.md#keep-the-answer-with-ctrls) saves an AI chat as a small, clean file |

The kit watches, alerts and reports. You bring the AI models if you want them. It does not include the voice service or the network controller link, which stay in the private deployment.

## What is real, and what is next

The pictures above show the private deployment on 25 December 2026. [Current status](docs/current-status.md) lists what was tested and what was not. The [long-term design](docs/architecture.md) adds a firewall machine, a backup internet link and a separate model for other jobs.

![The order of work: a safe core, then services people use, then future goals](docs/diagrams/roadmap.svg)

Four rules hold throughout ([all of them](docs/principles.md)):

- A person approves anything important.
- Saved text is information, never an instruction.
- New tools only look until they have earned more.
- When the evidence conflicts, stop and ask.

## The question at the top

It belongs to the network, and to a novel that has been growing beside it for 20 years. The story stays out of this repository. Mostly. [Where the two meet](docs/novel-and-seravo.md)

## Find your way around

| If you want to | Start here |
|---|---|
| Run it | [Starter kit](starter-kit/README.md), [what to gather first](starter-kit/INFORMATION_CHECKLIST.md), [prompts for an AI assistant](starter-kit/PROMPT_GUIDE.md), [script guide](starter-kit/SCRIPT_GUIDE.txt) |
| Know what is true today | [Current status](docs/current-status.md), [earlier December update](docs/fleet-monitoring-update.md), [roadmap](docs/roadmap.md) |
| Understand the design | [Architecture](docs/architecture.md), [Seravo-0 and its limits](docs/seravo-0.md), [network roles](docs/network-roles.md), [machines](docs/fleet-clients.md), [principles](docs/principles.md) |
| Follow the mechanics | [Checking machines](docs/polling.md), [alerts](docs/ntfy-alerts.md), [sample messages](docs/report-examples.md), [phone commands](docs/command-bridge.md), [network controller](docs/controller-integration.md), [program logic](docs/program-logic.md) |
| Look after it | [Monitoring and protection](docs/monitoring-and-protection.md), [mesh and updates](docs/mesh-and-updates.md), [adding a machine](docs/safe-client-enrollment.md), [software used](docs/stack.md) |
| See how it is made | [The AI team](docs/ai-team.md), [the AI swarm](docs/ai-swarm.md), [Jenny](docs/jenny.md), [workflow](docs/workflow.md), [all the diagrams](docs/illustrations.md), [glossary](docs/glossary.md) |
| Imagine what comes next | [Future integrations](docs/future-integrations.md), [the novel](docs/novel-and-seravo.md) |
| Help, or check the rules | [Contributing](CONTRIBUTING.md), [what is public and what is withheld](docs/about-this-repository.md), [private and public notes](docs/private-public-docs.md) |

**Related projects:** [RJ45 client link](https://github.com/cy-studios-redleaf/rj45-client-link) joins two computers with one cable and finds the fault when it fails. [Flipper fleet kit](https://github.com/cy-studios-redleaf/flipper-fleet-kit) reaches a machine by its serial port when the network is gone.

Ideas, questions and pictures of your own fleet are welcome in [Issues](https://github.com/cy-studios-redleaf/project-25-26-seravo-0-sapor/issues). Leave real names and addresses out.

Free to use, change and share under the [MIT licence](LICENSE).

<p align="center"><sub>○</sub></p>

<!--
  You read the source. Good.
  If you ever find three slashed lines scratched on a wall, someone once had signal there.
  cd starter-kit && python3 demo.py --sing
-->
