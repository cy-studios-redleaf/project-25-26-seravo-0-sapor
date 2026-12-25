# Network roles

Status, hardware classes and interactions are in [fleet-clients.md](fleet-clients.md).

Roles only. Devices, addresses and names are deliberately left out.

![The four access tiers, from most to least](diagrams/access-tiers.svg)

The tiers are the intended design, from most to least access.

| Role | What it does |
|---|---|
| AI orchestrator | Runs Seravo-0, the Docker sandbox and the short-term memory store. The central brain. |
| Edge scout clients | Dell laptops. Lightweight machines that report to the orchestrator. They show local stats and a high-level view of the network. One doubles as the template for new clients. |
| Edge enforcer | Security node at the router edge. It watches the sandboxed IoT network and is built to fail defensively. |
| Long-term archivist | Immutable vault. Today it is a separate disk inside the orchestrator; a dedicated machine on a direct link is planned. |
| Core resource and console | Main management machine. |
| Router and controller host | TP-Link Omada hardware controller and router. Handles DHCP and routing. The orchestrator, not the router, advertises the home network to the mesh. |
| Backup uplink (planned) | A second portable router with a cellular hotspot, held as a standby internet path if the satellite service has problems. |
| Burst compute (planned) | Asleep-by-default clients woken for heavy model work. |
| Field router | Serves a remote or roaming LAN. |
| Mobile approvers | Phone and tablet used to approve or deny AI actions. |
| Internal auditor | A role that reviews the sandboxed IoT traffic logs weekly. |
| Creative and failover node | Hosts the novel workspace and a creative LLM. It is also the high-availability backup for Seravo-0. |

## Access tiers

1. Unrestricted admin
2. Mobile admin
3. Portable bridge
4. Limited watch-only
