# Operating systems and software

```mermaid
flowchart TB
    subgraph Orch["Orchestrator: Pop!_OS"]
        Timers["systemd timers"] --> Py["Python jobs"]
        Py --> Ntfy["ntfy server"]
        Oll["Ollama"]
        Dock["Docker: chat front end,<br/>private Git server"]
    end
    subgraph Hub["Windows hub"]
        Voice["Voice service"] --> Oll2["Ollama"]
    end
    subgraph Lap["Linux laptops"]
        Pulse["Health pulse"]
        HA["Home Assistant<br/>(on two laptops)"]
    end
    Pulse -->|over Tailscale| Ntfy
    Py -->|controller API| Omada["TP-Link Omada"]
```

Product names and categories only. Versions, configurations, hostnames and ports are withheld on purpose.

## Hardware by vendor
- **Dell:** Precision laptops (orchestrator and operator console), OptiPlex micro-PCs, a 5000-series laptop, a USB-C dock and reconditioned laptops. Exact models `[REDACTED]`.
- **TP-Link Omada:** hardware controller, wired VPN router, managed switch and EAP access points. Firmware and configuration `[REDACTED]`.
- **GL.iNet:** OpenWrt portable router.
- **TP-Link portable router (planned):** second, backup portable router with a cellular hotspot for uplink failover.
- **Samsung Galaxy and other Android:** phones and a tablet.
- **Windows laptop and PC**, a **Linux laptop with an NVIDIA GPU**, a smartwatch, and IoT devices (floodlights, cameras, plugs, an Emerson Sensi thermostat, a Legrand router, Google Nest speakers, a TV, a printer).

## Operating systems
- **Pop!_OS (Ubuntu-based Linux, 24.04 LTS):** the AI compute backbone: the central brain and the other heavy AI nodes. Chosen for its out-of-the-box NVIDIA GPU handling and power management for local inference, and for a solid systemd base for the scheduled jobs.
- **Debian Linux:** planned for a field router.
- **Android:** mobile approvers and the architect's uplink.
- **OpenWrt:** the GL.iNet portable router.
- **Windows 10/11:** kept on purpose, not by accident. The fleet does not force a Linux-only world, so Windows tools and workflows that have no good Linux equivalent stay available. The Windows hub joins the mesh and runs a native Python telemetry agent that bridges it to the Linux core.

## Linux services and tooling
- **systemd:** timers and services for scheduled jobs.
- **Docker and Docker Compose:** keeps the host clean and avoids dependency clashes. Hosts the chat front end (Open WebUI) and the vector store behind archive memory `[REDACTED: ports, volumes]`. Untrusted code and packet analysis are meant to run in short-lived sandbox containers.
- **Samba:** a shared audit folder for clients. `[REDACTED: shares, accounts, paths]`
- **cron:** lightweight scheduled checks on clients.
- **ntfy:** push notifications to the phone and tablet, from a private server.
- **Git and GitHub CLI:** version control and sync.
- **SSH:** key-based remote access between clients.

## Network
- **Tailscale:** the encrypted mesh overlay that joins every client (see [mesh-and-updates.md](mesh-and-updates.md)). `[REDACTED: tags, ACLs, routes, keys]`
- **TP-Link Omada SDN:** router, switching and Wi-Fi management through the hardware controller. `[REDACTED: sites, VLANs, SSIDs, credentials]`

## AI stack
- **Ollama:** runs the local models.
- **Models:** Qwen2.5-Coder (three sizes), Llama 3, and custom Seravo-0 models on the orchestrator and the Windows hub.
- **Aider:** applies bounded code repairs.
- **LiteLLM:** router between tools and models.
- **Open WebUI:** chat front end for local models.
- **Cloud assistants:** Claude, Gemini, Microsoft Copilot and GitHub Copilot, in that order of preference; Codex and Continue have also been used.
- **Home Assistant:** running privately; linking it to the voice assistant is planned.

See [program-logic.md](program-logic.md) for how these pieces connect.

## Languages and libraries
- **Python 3** with virtual environments, plus Bash and PowerShell.
- Libraries for file watching, HTTP, system metrics and web APIs.

## Editor
- **VS Code** with Python, Pylance, Bash and PowerShell support, used over SSH from other clients.
