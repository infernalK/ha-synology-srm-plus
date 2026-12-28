<p align="center">
  <img src="https://raw.githubusercontent.com/infernalK/ha-synology-srm-plus/main/custom_components/synology_srm_plus/brand/icon.png" alt="Synology SRM Plus logo" width="140">
</p>

# Synology SRM Plus

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=infernalK&repository=ha-synology-srm-plus&category=integration)
[![Validate](https://github.com/infernalK/ha-synology-srm-plus/actions/workflows/validate.yaml/badge.svg)](https://github.com/infernalK/ha-synology-srm-plus/actions/workflows/validate.yaml)
[![License](https://img.shields.io/github/license/infernalK/ha-synology-srm-plus)](LICENSE)

**English** · [Français](README.fr.md)

**Everything your Synology router knows, inside Home Assistant: health, real traffic, Wi-Fi, every client, security and parental control, with ready-made dashboard cards.**

Developed and tested on an **RT2600ac (SRM 1.3.2)**. The built-in `synology_srm` integration only lists the connected devices; this one exposes the router itself. It works alongside the built-in integration (different domain) and is set up from the UI.

## What you get

| Group | Entities |
|---|---|
| Router | status, uptime, firmware, model, **real throughput** (rx / tx, including hardware-accelerated traffic), connected devices; the same for each **other node** (Wi-Fi access point / repeater such as an MR2200ac): status, uptime, firmware, model, connected devices, throughput |
| Firmware | an **update** entity that says when SRM offers a newer version (checked every 6 hours; it has no install button, updating stays in SRM) |
| CPU / memory | CPU usage, user / system share, load average (1 / 5 / 15 min), memory and swap usage, memory details (diagnostic) |
| Clients | online clients, **one sensor per connection** (Wi-Fi 2.4G, Wi-Fi 5G, Wired) whose attributes list every attached client, **offline clients with their last connection**, client download / upload (total and per connection) |
| Wi-Fi | per band: channel, throughput, average signal, client count; width / power / mode as attributes. **Per Wi-Fi network** (the SRM profile, for example *IOT*): client count (with the bands and SSIDs in use) and download / upload |
| Network | IPv4 / IPv6 connection status, network mode (router / bridge), external IPv4 / IPv6 (+ DDNS names; only a valid address is shown, and the IPv4 of the WAN connection is used when the router's external-IP service gives none), Ethernet links (status, speed, IP) |
| Ports | link speed and link state of the WAN port and each LAN port |
| Firewall and DHCP | **pool usage** per network (share of the DHCP addresses leased or reserved); firewall rules, DHCP leases and reservations as counts with the full lists as attributes (**disabled by default**: they list names and addresses, enable them in the entity settings); an **event** when a client joins the network for the first time and when the firewall rules or default policy change (also if it happened while Home Assistant was off); **repairs** when auto block is off or the firewall lets the Internet into your network |
| Storage | **USB disk usage** (%, used, total), disk and volume activity |
| Security | threat events (24 h / 7 days), new devices, admin sessions, blocked IPs and **blocked devices**, **Wi-Fi block list** (the system list that applies to every SSID, with broadcast-storm prevention), **custom MAC filters** and the Wi-Fi networks that use one, port forwarding rules, threat protection on/off, **warnings** when the admin interface is reachable from the Internet or someone connected from outside |
| Safe Access (parental control) | per profile: **its devices** (online or not, with their internet time), internet time, status, "blocked now" schedule, which filters are active, flagged websites; each client also shows its profile |
| Optional | presence entities (device trackers) for the clients you choose, or for all of them |

Polling interval: 60 seconds (slow-changing data is read less often to spare the router). Everything is read locally from the SRM web API (`https://<router>:8001`) with the [synology-srm](https://github.com/aerialls/synology-srm) library.

SRM models and firmwares differ: the integration reads the list of APIs your router offers and **only creates the entities whose API exists**. Missing ones are skipped without errors.

### Client details

Each connection sensor (e.g. `sensor.<router>_clients_wi_fi_5g`) has a `clients` attribute: for every device, its name, MAC, IPv4 / IPv6, Wi-Fi band, SSID and profile, signal, link rate, download and upload rates, device type, router node and the QoS / guest / blocked / parental-control flags. The *Offline clients* sensor lists the devices the router knows but that are gone, with the time they were **last seen** (kept across restarts). These attributes are kept out of the recorder, so they do not bloat the database.

If you prefer one entity per device, use the **presence tracking option** (*Configure* on the integration): pick the clients that get a presence entity, or track every client. Unselected clients are removed again, no ghost entities. It is the same idea as the built-in integration, so keep only one of the two if you do not want duplicates.

If you do not use Safe Access, untick **Use Safe Access** in the same *Configure* dialog: its calls are no longer made and its entities are deleted.

The router's certificate cannot be verified (SRM uses its own), so the connection is not checked as before. Instead the fingerprint seen when you add the router is remembered, and a **repair** warns you if it changes later (a renewed certificate, or someone in between): you confirm the new one from the repair. Nothing ever stops working because of it.

A new router is named after its model (for example *RT2600ac*) instead of its address; routers already set up keep their name.

On the *Threat prevention* card, `show_admin_sessions: false` hides the list of admin sign-ins under the tiles (the count stays); the list is shown by default.

On the *Access control* card, `show_blocked_ips: false` hides the list of auto-blocked IP addresses and keeps only their number (handy when the router blocks tens of thousands); the list is shown by default.

## Dashboard cards

Six cards are included and loaded automatically (no resource to add):

| Router card | | Clients card |
|---|---|---|
| ![Router card](https://raw.githubusercontent.com/infernalK/ha-synology-srm-plus/main/docs/images/router-card.png) | ![Router card, details](https://raw.githubusercontent.com/infernalK/ha-synology-srm-plus/main/docs/images/router-card-details.png) | ![Clients card](https://raw.githubusercontent.com/infernalK/ha-synology-srm-plus/main/docs/images/clients-card.png) |

| Threat prevention card | Access control card | Safe Access card |
|---|---|---|
| ![Threat prevention card](https://raw.githubusercontent.com/infernalK/ha-synology-srm-plus/main/docs/images/threat-card.png) | ![Access control card](https://raw.githubusercontent.com/infernalK/ha-synology-srm-plus/main/docs/images/access-card.png) | ![Safe Access card](https://raw.githubusercontent.com/infernalK/ha-synology-srm-plus/main/docs/images/safeaccess-card.png) |

*Rendered with neutral sample data. In Home Assistant the client icons are Material Design icons (the emoji here are stand-ins used by the preview harness) and the colors follow your theme.*

```yaml
type: custom:synology-srm-router-card     # gauges, traffic, bands, Wi-Fi access points (repeaters), ports per router, USB, storage
networks_by_band: true                    # optional: one tile per Wi-Fi network and band ("IOT · 2.4G") instead of one per network (default: false)
show_unlinked_ports: false                 # optional: hide the Ethernet ports that have no link (default: true)
traffic_by: both         # optional: client traffic per Wi-Fi band (bands), per Wi-Fi network such as IOT (networks) or both (default); two separate sections
hidden_sections: [load, storage]   # optional: blocks to hide: gauges, load, traffic, networks, wifi, access_points, network, ports, storage (default: none)
```

```yaml
type: custom:synology-srm-clients-card    # every client, offline ones included
title: Clients
sort_by: download        # download | upload | signal | ip | name | last_seen
groups: [5G, 2.4G]       # optional filter (also: Wired, Offline); 5G also covers 5G-1 and 5G-2 on tri-band models, or name one radio exactly
filter_by: both          # optional: two rows of filter chips that combine: per connection (band, wired, offline) and per Wi-Fi network such as IOT (connection | network | both, default both)
max_height: 500          # optional, px
```

```yaml
type: custom:synology-srm-threat-card     # threat prevention: events, new devices, admin sessions, exposure
show_admin_sessions: false                # optional: hide the admin sign-in list, keep the count (default: true)
```

```yaml
type: custom:synology-srm-access-card     # access control: blocked IPs (auto-block), Wi-Fi block list, MAC filters, blocked devices
show_blocked_ips: false                   # optional: hide the list of blocked IPs and keep only their number (default: true)
```

```yaml
type: custom:synology-srm-safeaccess-card # Safe Access (parental control): time online, status, schedules per profile
type: custom:synology-srm-trackers-card      # the clients followed as device trackers, online first (show_offline: false hides the offline ones)
```

After the first install, reload the page **without cache** (Ctrl+Shift+R, or Cmd+Shift+R on Mac; in the mobile app, *Settings → Companion app → Reset frontend cache*) so the cards are picked up. The integration shows a notification to remind you.

Every card has a **visual editor** (edit the card in the dashboard): title, router and the options above, no YAML needed. The cards find the integration's entities on their own; add `device_id: <id>` if you have several routers. In the clients card, click a client to expand all its details, double-click to open its connection sensor. A ready-made dashboard is in [dashboards/synology-srm.yaml](dashboards/synology-srm.yaml). The cards follow your Home Assistant language (English or French).

## Install

### HACS

1. In HACS, search for **Synology SRM Plus** and download it (or use the button at the top of this page).
2. Restart Home Assistant.
3. *Settings → Devices & services → Add integration → Synology SRM Plus*.

### Router account

Use an **administrator** account on the router (a dedicated one such as `ha` is recommended), **without two-factor authentication**: the integration cannot enter the code. Default port is `8001`; the certificate is usually self-signed, so *Verify SSL* is off by default.

## Units and caveats

- **Client traffic** sums the per-device `transferRXRate` / `transferTXRate` reported by SRM. While a 4K video played on one 5 GHz client, that device reported about 4.1 million, consistent with bytes per second (~33 Mbit/s).
- **Router throughput** (`rx` / `tx`) comes from the mesh node list and includes traffic the router forwards in hardware. Which direction `rx` and `tx` mean for your network is not documented by Synology.
- The per-interface rates (`br0`, `eth2`…) come from the system utilization API and stayed near zero during that 4K stream, so they appear to miss hardware-accelerated forwarding. They are disabled by default on new installs.
- USB sizes are reported in MiB (a 32 GB key shows about 29 000).
- Load averages are reported by SRM multiplied by 100 and are divided back.
- The Wi-Fi signal value is shown as a percentage; Synology does not document its scale.
- Safe Access internet time is in minutes, over a 24-hour window (a device that is always online shows about 24 h).
- **Last seen** only starts when the integration is installed: devices that were already offline have no date until they reconnect.

## Exploring your router

The router exposes hundreds of API endpoints and models differ. To help map what yours offers, call the service `synology_srm_plus.explore_api` (*Developer tools → Actions*, optional `filter` such as `Wifi`). It runs in the background for a few minutes, calls only read-only `get` / `list` methods, skips anything that looks like it could have a side effect, and writes what answers to the Home Assistant log (INFO level for `custom_components.synology_srm_plus`).

The log output is **masked**: passwords, keys and PINs, account and host names, SSIDs, MAC addresses and public IP addresses are replaced (private addresses are shortened). Names that do not sit under a recognised key (for example profile names) are not detected, so please skim it before sharing.

## Privacy

The SRM API takes the account, password and session id as URL parameters, and HTTP libraries quote URLs in their errors and debug logs. This integration scrubs them (`passwd=***`) from its own messages and from the `urllib3` loggers, never logs a traceback of a failed login, and masks addresses, MAC addresses, names and secrets in the diagnostics file. The Wi-Fi network settings are reduced to harmless fields before being stored, because the raw payload holds the Wi-Fi passwords.

## Troubleshooting

Two read-only actions (*Developer tools → Actions*) help when something looks wrong. Paste their result when asking for help:

- `synology_srm_plus.debug_report`: a short text report with the versions, the routers and their ports, where the external address comes from, the threat statistics, storage, the number of Wi-Fi networks and the entities without a value. It contains no names, addresses or MAC addresses.
- `synology_srm_plus.check_parallel`: asks the router three different questions at the same time, with and without the protection against mixed-up answers, and counts the answers that belong to another question (about ten seconds).

If the values look wrong after an update, reload the page without cache: the footer of the router card shows the version of the cards in use (`cards v…`).

## Help us support more models

This was built on a single router, so feedback from other models is very welcome. Open an issue using the template and attach the **diagnostics file**: *Settings → Devices & services → Synology SRM Plus → ⋮ → Download diagnostics*. It lists the API names your router offers (with their versions) and the raw payloads, with addresses, host names, serial number and credentials redacted, plus the same short report as `debug_report`. The state of the main entities is listed without entity ids or external addresses. Please still skim it before posting.

## Changelog

The changes of every version are in [CHANGELOG.md](CHANGELOG.md) (English) and [CHANGELOG.fr.md](CHANGELOG.fr.md) (French).

## License

MIT, see [LICENSE](LICENSE).
