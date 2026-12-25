# Fleet starter kit

**Your phone hears about it when a machine at home goes quiet.** One message when it drops, one when it returns, and silence the rest of the time.

It is plain Python for Linux, with nothing else to install, no account and no AI required.

## See it work first

```sh
python3 demo.py
```

This plays one bad night on a pretend fleet in about 20 seconds. The alerts are decided by the same code that watches real machines, and nothing touches your network:

```
02:15  🟢 hub  🟢 scout  🟢 medic  🔴 archivist
       The backup box drops off the network.
       📱 📡 NODE OFFLINE · archivist (Backup disk box)

02:20  🟢 hub  🟢 scout  🟢 medic  🔴 archivist
       Still down. You already know, so your phone stays silent.
```

## Set it up for real

You need one Linux machine that is always on.

1. **Copy** [fleet-workbook.xlsx](fleet-workbook.xlsx) to `my-fleet.xlsx` and fill it in, using Excel or LibreOffice. Git ignores your copy. **One machine can have several roles**, so a single strong computer can be the hub, the local AI and the media server. Mark exactly one machine as the hub.
2. **Build** your settings. If something is wrong, it lists every row to fix:

   ```sh
   python3 workbook.py build my-fleet.xlsx
   ```
3. **Practise.** This checks your machines and prints alerts instead of sending them. The first run only learns what normal is, so run it, switch one machine off, and run it again:

   ```sh
   python3 src/fleet_poll.py --manifest config/fleet_manifest.json
   ```
4. **Go live.** Install the free [ntfy](https://ntfy.sh) app, subscribe to the topic saved in `config/fleet.env`, and add `--send` to the command above.
5. **Leave it running** with a timer. The [safe adopter workflow](#safe-adopter-workflow) covers that and other machines.

### Let an AI assistant help

![Four ways to give your workbook to an AI assistant, and Ctrl+S to keep the answer](../docs/diagrams/ai-routes.svg)

Your workbook can go to an assistant four ways. Each sends a **brief**: your machines, roles and goal, with names, addresses and your alert topic left out or replaced with `[private]`.

| You use | Run this |
|---|---|
| **A web chat** (Claude, Gemini, Copilot, ChatGPT) | `python3 workbook.py send my-fleet.xlsx --to clipboard`, then paste |
| **VS Code** | `python3 workbook.py send my-fleet.xlsx --to vscode` opens its chat with the brief attached |
| **A terminal assistant** | `python3 workbook.py brief my-fleet.xlsx \| claude -p "Review my fleet"` |
| **A model on your own computer** | `python3 workbook.py send my-fleet.xlsx --to ollama --model llama3.2` |

In VS Code you can also choose **Terminal → Run Task** and pick one of the *Fleet* tasks.

To keep a local model that always knows your fleet, add a name. Run it again when your workbook changes:

```sh
python3 workbook.py send my-fleet.xlsx --to ollama --model llama3.2 --save-as my-fleet
ollama run my-fleet
```

- **You see it first.** `send` shows the text and asks before it goes anywhere. Look for private details in your notes, because it cannot recognise every one. With `brief` and a pipe there is no question, so read the brief once beforehand.
- **Do not upload the workbook itself** to an online assistant. It holds your real addresses.
- **Answers are advice.** The assistant suggests changes to type into the workbook. Small models make more mistakes, so check what they say.

### Share the work between your own models

Have more than one computer? Write each machine's Ollama model in the workbook's **AI model** column and build again. Then:

```sh
python3 swarm.py demo                                  # the idea, with pretend machines
python3 swarm.py check                                 # measure your own
python3 swarm.py ask "Why is my Wi-Fi slow?" --review  # best machine answers, another checks
```

Long questions go to the machine that reads fastest, and another takes over if it is switched off. Ollama has no password, so let other machines reach it only over your private mesh. [How it works, and what it cannot do](../docs/ai-swarm.md)

### Keep the answer with Ctrl+S

[save-chat.user.js](browser/save-chat.user.js) turns **Ctrl+S** on an AI chat page into a small, clean file. It scrolls up to load the older messages, then saves the conversation as JSON. If you select some text first, it saves only that.

1. Add [Tampermonkey](https://www.tampermonkey.net/) to your browser. In Chrome, also turn on **Allow User Scripts** in the extension's details.
2. [Open the script](https://raw.githubusercontent.com/cy-studios-redleaf/project-25-26-seravo-0-sapor/master/starter-kit/browser/save-chat.user.js) and choose **Install**.
3. On Gemini, ChatGPT, Claude, Copilot or a local Open WebUI, press **Ctrl+S**.

The file goes to your downloads folder. To feed an archive, set the browser's download location to your ingress folder, or move the file there.

It runs only on the chat sites listed at the top of the script, and it has no code that sends anything out. Email addresses and common key formats are replaced, but read a file before you share it. Chat sites change often: for a long chat, check that the first message is there. **Ctrl+Shift+S** is left to your browser.

## How it fits together

![How the starter kit fits together](../docs/diagrams/starter-kit.svg)

- **Finds** each machine by its hardware address first, so a changed IP address does not confuse it.
- **Alerts** only when something changes, with one reminder a day while a machine stays down.
- **Notices silence** through a small health file from each client.
- **Reports** once a day.
- **Wakes** sleeping machines only if you marked them and asked for it.
- **Checks its own project** and [keeps private and public notes apart](../docs/private-public-docs.md), if you want that.

It works without AI, and it does not include a model, a network controller link or the author's real settings. An installed kit is not proof that a machine is healthy; [monitoring and protection](../docs/monitoring-and-protection.md) explains what the reports can and cannot tell you.

## What is in the box

```
README.md                    this file
demo.py                      a pretend night, no setup and no network
fleet-workbook.xlsx          the blank spreadsheet to copy and fill in
swarm.py                     shares questions between AI models on your own machines
workbook.py                  spreadsheet to settings, or to an AI assistant
browser/save-chat.user.js    Ctrl+S saves an AI chat as a small file
PROMPT_GUIDE.md              prompts to paste into an AI assistant, in order
INFORMATION_CHECKLIST.md     the facts to gather before you prompt
SCRIPT_GUIDE.txt             complete script/block and connector reference
install.sh                   per-user install of files and systemd timers (nothing runs as root)
fleetctl.py                  standard-library adoption, SSH verification and owned-file lifecycle
build_package.sh             builds fleet-kit.zip from this folder
requirements.txt             none: Python 3.9+ standard library only
src/
  ntfy_notify.py             styled publish, retries, disk spool, size cap, dry-run by default
  resolver.py                MAC first, mesh second, last-known address last
  fleet_poll.py              the poll loop; alerts on state change only; writes state/fleet_status.json
  heartbeat.py               client health file for the hub to collect
  node_pulse.py              per-node vitals snapshot and state-change alerts, for every client
  wol_healer.py              Wake-on-LAN for wake_required nodes, dry-run unless --apply
  daily_status.py            the daily report
  project_monitor.py         read-only local repo/evidence assessment; writes project status
  ntfy_reports.py            read-only widget: pulls recent ntfy messages into a local report
  docs_publish.py            private-to-public Markdown staging, review checks and local index
config/
  fleet.env.example          your ntfy topic and site name
  fleet_manifest.example.json  your inventory, by role
  maintenance.example.json   required checks, age limit and connector implementation policy
systemd/                     poll, heal, daily, heartbeat, pulse and optional hourly project units
tests/                       standard-library unittest checks
```

## Safe adopter workflow

For private mesh/private deployment/Seravo-0 knowledge, follow the
[two-tier documentation workflow](../docs/private-public-docs.md).
`python3 fleetctl.py docs --help` lists the local-only `stage`, `apply`, `check` and
`index` actions. Private publishing configuration is separate from adopter userconfig;
it is never included in deployments. Configure `documentation_publish_config` in the
private maintenance policy or reports intentionally remain at ATTENTION.

Review the [threat model](../docs/monitoring-and-protection.md#adopter-threat-model) first. Python 3.9+ uses only the standard library; applied installation needs Linux, a systemd user session and writable user-owned directories. Remote adoption additionally needs OpenSSH `ssh`, `scp`, `ssh-keyscan`/`ssh-keygen` for explicit fingerprint trust, key-based login and remote Python/systemd. No root, sudo, passwords or agent forwarding are used. This is an operator-run workflow, not unattended deployment.

**Every `x-…` identifying value below is masked and explicitly non-operational.** Replace it privately; never run the examples unchanged. `hub`/`client` and the default unit prefix `fleet` are public role/default labels.

1. **Choose names and paths before installing.** Kit name, unit prefix, hub/client labels and node name must match `^[a-z][a-z0-9-]{0,31}$`. Default settings are kit/prefix `fleet`, installation `~/fleet-kit`, role `hub`, labels `hub`/`client`. Use a distinct prefix and directory for a separate installation; prefixes name units such as `fleet-poll.timer`. The destination must be strictly below the target user's home, absolute or `~/`-relative, without spaces, parent-directory escape, symlinks or writable ancestors. Client operations require an explicitly chosen `--node-name`; a kit label is not device identity.
2. **Initialise private choices** from `starter-kit/`:

   ```sh
   python3 fleetctl.py init --output state/x-adopter.json \
     --kit-name x-kit --unit-prefix fleet --install-dir /home/x-user/x-kit \
     --role hub --hub-label hub --client-label client --host x-user@x-host
   ```

   `init` creates a mode-0600 JSON file exclusively; it refuses an existing output and does not install or contact a host. `state/` is ignored in this checkout; protect that directory too. `--userconfig state/x-adopter.json` loads it on later commands; explicit options override saved choices. For a client choose `--role client --node-name x-node` at initialisation. Do not edit identity choices between deployment and uninstall: retain the original userconfig.
3. **Prepare and check private runtime configuration.** Edit `config/fleet.env` and, for a hub, `config/fleet_manifest.json` from reviewed examples; keep files mode 0600 and private directories mode 0700, owned by the acting user. The examples deliberately contain invalid placeholders. Remove or privately replace all runtime placeholders; validate names, MACs, ports and permitted destinations yourself. Do not put shell expressions into `fleet.env`: it is parsed as data, never sourced.

   ```sh
   python3 fleetctl.py check --userconfig state/x-adopter.json
   ```

   This reads local config without network or service changes; it is not a live health check. Config files are **not transferred by default**. Prepare destination config privately, or deliberately opt in to each exact permitted filename with repeated `--include-config fleet.env`, `--include-config fleet_manifest.json` or `--include-config maintenance.json`. Never include private keys, archives or state.
4. **Verify SSH identity separately.**

   ```sh
   python3 fleetctl.py connect --userconfig state/x-adopter.json
   ```

   SSH is noninteractive: `BatchMode=yes`, `StrictHostKeyChecking=yes`, `ForwardAgent=no`, password and keyboard-interactive authentication disabled. Unknown/changed keys halt. Pre-provision independently verified known-hosts entries, or explicitly use `--trust-host-key --expected-fingerprint SHA256:x-out-of-band-fingerprint` after obtaining the actual fingerprint through a separate trusted channel. That masked fingerprint is intentionally invalid. The trust option matches the scanned key against the supplied fingerprint and uses a temporary, private per-operation known-hosts file; it is not automatic TOFU or a global trust change. `connect` runs a fixed remote Python home/UID check, not a deployment.
5. **Review the exact plan, then approve deployment.**

   ```sh
   python3 fleetctl.py deploy --userconfig state/x-adopter.json
   python3 fleetctl.py deploy --userconfig state/x-adopter.json --apply
   ```

   The default deploy prints the exact source-file SHA256 manifest and changes no files, network or services. `--source` selects a reviewed kit tree, not an arbitrary archive installer. Applied deployment stages only a fixed public-file whitelist (plus explicitly selected config), rejects unknown/missing entries and verifies checksums before installation. Checksums prove integrity, **not authenticity**: review source/provenance independently. Applied installation writes files and generated user units, records ownership in `.fleetctl-installed.json` and reloads the user daemon. It never creates a backup.
6. **Inspect before activating.** `python3 fleetctl.py status --userconfig state/x-adopter.json` compares recorded files with installed bytes; it is not live fleet/service-health evidence. Units stay disabled by default. Only `deploy --apply --enable` requests entrypoint activation; review the activation limitations below first. `--send` separately permits poll/daily delivery. Neither flag authorises live Wake-on-LAN, external connectors, lingering or AI actions. Configure genuine project evidence separately; installing units cannot promote a connector to verified.

   Explicit activation selects hub poll/daily timers or the client heartbeat timer; the project timer is eligible only with `--repo` pointing to an existing reviewed target-side Git checkout. The heal timer is never selected by `--enable`, and its generated service has no live-wake `--apply`. A deployed kit tree is not that Git checkout. Configure destination runtime files before approval (or explicitly select their transfer) and retain the original deployment choices for lifecycle commands. Reinstalling without `--enable` does not stop timers you previously enabled; inspect their real state with `systemctl --user status` before making changes.

### Reinstallation, rollback and uninstall

Repeat only with the same choices and unchanged managed bytes: matching owned files are idempotent, while unowned collisions or changed managed files halt rather than being overwritten. An edited/private config is not silently reset. This is not an in-place upgrade/merge or backup mechanism; inspect conflicts and preserve needed data yourself before any deliberate replacement.

Review `python3 fleetctl.py uninstall --userconfig state/x-adopter.json` first; add `--apply` only after inspecting its ownership-bound removal plan. Uninstall removes only recorded, unchanged managed content, not arbitrary directory contents; private configuration, modified files and runtime state need separate operator review. Do not use a recursive directory deletion as rollback. For a failed partial deployment, inspect the reported files/staging location before retrying; retained data is not a backup.

### Local install compatibility

`./install.sh` (hub) and `./install.sh client --node-name x-node` remain supported local entrypoints through the same installer. The client node placeholder must be replaced privately. The wrapper never enables timers and does not support `--enable`; it is not an alternative trust/overwrite bypass. Inspect generated units and edit private config before manual activation. Use `fleetctl.py status`/`uninstall` with matching installation choices for owned-file inspection/removal.

## Runtime setup after adoption

1. **Install ntfy on your phone** (Android or iOS) and subscribe to a long random topic name. Generate one:
   ```
   python3 -c "import secrets; print(secrets.token_urlsafe(32))"
   ```
   The generated value is private runtime data, not a public example; never paste it into prompts or shared output.
2. **Get the kit** onto the hub machine (the always-on Linux box that will do the polling):
   ```
   cd starter-kit && ./install.sh
   ```
   The local wrapper installs runtime files to `~/fleet-kit`, creates initial private example config only when absent, and installs user units without enabling them. The project unit needs a reviewed repository path before activation; an unconfigured path is not deployment evidence.
3. **Edit `config/fleet.env`:** set `NTFY_TOPIC` and `SITE_NAME`.
4. **Check delivery:**
   ```
   cd ~/fleet-kit && FLEET_ENV=config/fleet.env python3 src/ntfy_notify.py
   ```
   A test message should reach your phone. With no topic set, it prints instead of sending.
5. **Fill in the machines:** use the [workbook](#set-it-up-for-real), or edit `config/fleet_manifest.json` by hand: one entry per machine, by role. Find MAC addresses with `ip link` on each machine, or from your router's client list. The public `x.x.x.x`, `xx:xx:xx:xx:xx:xx` and `x-mesh-host` values are non-operational; replace them privately before use. Never run against the example inventory unchanged.
6. **Dry-run notification delivery during a real poll** (probes and writes local state, but sends no alert):
   ```
   python3 src/fleet_poll.py --manifest config/fleet_manifest.json
   ```
   The first reachability observation seeds state; later reachability changes produce alerts. With `heartbeat_dir` configured, a missing, invalid or old heartbeat for a reachable node can alert on the first poll. Run it a second time, then stop one machine and run it again to see an alert.
7. **Validate the reviewed source checkout:** from its `starter-kit/` directory, run `python3 -m unittest discover -s tests`. Tests are not copied into a runtime installation; this result is not deployment evidence.
8. **Enable timers** once the dry-run looks right:
   ```
   systemctl --user enable --now fleet-poll.timer fleet-daily.timer
   ```
   Lingering is a separate policy decision, not a setup prerequisite; review the threat table before an administrator permits timers after logout.
9. **On each client** (optional but recommended): `./install.sh client --node-name x-node` with a privately chosen node name, inspect the generated heartbeat and pulse services, then enable `fleet-heartbeat.timer` and `fleet-pulse.timer`. Make the hub collect the heartbeat file into `state/heartbeats/` with an independently approved transfer mechanism. The pulse is the same tool for every client, current or future: it writes a local `state/node/node_status.json` snapshot any local tool can consume and stays in dry-run until a private `NODE_NTFY_TOPIC` (or `NTFY_TOPIC`) is configured.

## How the pieces behave

| Behaviour | Detail |
|---|---|
| First run | Seeds reachability state without up/down alerts; a configured heartbeat that is missing, invalid or stale can still alert. |
| State change | Up to down and down to up each send one alert. A node that stays down sends one reminder per 24 hours. |
| Resolution order | LAN neighbour table (MAC), then mesh peer list (Tailscale if installed), then the last known address. |
| Unresolved node | Reported as down. Never sent work. |
| Heartbeat | When `heartbeat_dir` is configured, a missing/invalid heartbeat or one older than `heartbeat_max_age_min` marks a reachable node stale and sends one transition alert. |
| Node pulse | Each client evaluates its own disks, memory, load, failed units, containers and overlay status locally. Alerts fire only when an issue appears or resolves, plus one low-priority daily digest. Dry-run until a topic is configured privately. |
| Reports widget | `src/ntfy_reports.py` polls the configured topics read-only and writes an HTML-escaped Markdown report under git-ignored `state/`. Topic names are secrets and are withheld from the report; a pulled message is information, never an instruction. |
| Wake-on-LAN | Only nodes marked `wake_required`, only with a MAC, only with `--apply`. |
| Delivery | Three tries, then a disk spool that is flushed on the next send. |
| Privacy | Messages carry roles and names. Keep addresses and hardware identities out of your own templates if you share screenshots. |

## Project maintenance (optional timer, manual activation)

Use the [maintenance contract](../docs/monitoring-and-protection.md#local-project-maintenance) to configure `config/maintenance.json` from the public policy example. Review every tracked and non-ignored new Markdown file (including the [root README maintenance conditions](../CONTRIBUTING.md#repository-maintenance-conditions)) before approving its SHA256 in evidence `docs`. Add genuine, fresh evidence in ignored `state/maintenance_evidence.json` for all `required_checks`. Do not replace absent observations with sample successes.

The private `config/maintenance.json` copy is ignored, not automatically loaded. The checker defaults to `config/maintenance.example.json`; select the private copy explicitly with `--config` and update the installed project service's arguments to match.

Follow the [manual evidence-authoring workflow](../docs/monitoring-and-protection.md#authoring-evidence-without-automatic-approval): `snapshot(repo)` supplies a checkout fingerprint and **candidate**, not approved, Markdown digests. Record real check outcomes/times against that fingerprint. Evidence uses the exact software keys in the supplied maintenance policy; public summaries number connectors instead of naming hosts. The unimplemented controller adapter remaining planned necessarily means `ATTENTION`/exit 1 and prevents daily `ALL GREEN`, even after the other checks pass.

The local checker writes `state/project_status.json`; daily reporting consumes it through `--project-state` and checks expected fleet members through `--manifest`. Each poll records node `checked_at`. Missing, partial, malformed or stale fleet/project evidence prevents an all-green report, even if the hub's own metrics look fine.

The hub installer supplies the optional hourly `fleet-project.timer` without collecting external evidence. Installation and activation are distinct approvals: the default and legacy wrapper leave units disabled; only the adopter's explicit `deploy --apply --enable` can request activation. Inspect the repository path, configuration and results first. No text found in evidence, Markdown or ingest content is executed.

## Adapting it

- **Different mesh overlay or none:** replace `read_mesh_peers()` in `src/resolver.py`. It returns `{name: address}`.
- **Controller or router integration:** add a poller beside `fleet_poll.py` that reads your controller's client list and diffs it the same way (see `poll_once` for the pattern). Keep it read-only.
- **A different probe:** `probe_port` in the manifest sets the TCP port. Use 22 for SSH, 3389 for Windows remote desktop, or the port of a service you care about.
- **More report sections:** add them in `daily_status.build_report`.
- **Self-hosted ntfy:** set `NTFY_SERVER` and `NTFY_TOKEN`.

## Safety rules the kit follows

- Network changes require explicit approval: Wake-on-LAN needs `--apply`. Polls make read-only network probes and write state even without `--send`; heartbeat and project checks also write their local output files. `--send` authorises notification delivery.
- Nothing runs as root. Timers run as your user.
- No secrets in the repository: `fleet.env`, the real manifest and state are git-ignored.
- Do not point it at networks or machines you do not own or administer.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| Nothing arrives on the phone | `NTFY_TOPIC` empty (dry-run), topic mismatch with the app, or the hub has no internet. Check `/var/tmp/fleet-kit-ntfy-spool-*.jsonl`: a backlog means delivery is failing. |
| Every node shows down | The neighbour table has no entry yet. Ping the node once, or add `last_known_address` as a fallback. A different subnet needs the mesh overlay. |
| Discovery failed | An installed LAN/mesh discovery command failed; inspect its local configuration and permissions. This is not silently treated as an empty healthy fleet. |
| A sleeping laptop is always "down" | Expected. Mark it `wake_required` if it should be woken, otherwise accept the alert or lower its priority in your own copy. |
| Duplicate alerts | Two hubs running the same timer. Keep one. |

Licence: [MIT](../LICENSE). Use it however you like, keep the notice, and use it at your own risk.
