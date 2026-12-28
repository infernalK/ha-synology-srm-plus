# Changelog

**English** · [Français](CHANGELOG.fr.md)

## Unreleased

- Fixed: the *<protocol> clients* VPN sensors showed the maximum number of simultaneous connections set in SRM, not the connected clients. They are now named *Max <protocol> connections* (entity ids already created do not change), and the `clients` attribute of the *VPN server <protocol> enabled* binary sensors is now `max_connections`. Connected users are counted by the *VPN connections* sensor.
- Setup: the form and the documentation now say that the account must not use two-factor authentication.
- Setup: after a failed attempt, the form keeps what was typed (except the password) instead of going back to `admin`.

## 0.9.1

- Fixed: the integration could stop reading the router for good, without any error, when the router restarted or a cable was pulled while a request was pending (sensors and presence stayed frozen until a reload). Every request now gives up after 30 seconds, the entities show as unavailable while the router does not answer, and reading resumes by itself.
- A session the router no longer knows (error 119) now leads to a new login.

## 0.9.0

- Firmware (issue #2): an *SRM update* entity turns on when the router says a newer SRM is available. It makes the same read-only check as SRM's update page, every 6 hours; nothing is downloaded or installed, and there is no install button. Tested on an up-to-date router only: the answer for an available update was read from SRM's own interface code.

## 0.8.0

- Router card: `hidden_sections` hides whole blocks (gauges, load, traffic, traffic per Wi-Fi network, Wi-Fi bands, access points, network, ports, storage), also from the visual editor (issue #2). Entities are not touched.

## 0.7.0

- VPN Plus server (issue #1): a *VPN connections* sensor (number of connected users, with the sessions as an attribute, kept out of the history), one *VPN server <protocol> enabled* binary sensor and one *<protocol> clients* sensor per protocol (SSL VPN, OpenVPN, L2TP/IPsec, PPTP, SSTP). Read only if the router offers the APIs; fields that look like secrets are dropped from the sessions.

## 0.6.2

- Clients card: `groups: [5G]` now also matches `5G-1` and `5G-2` on tri-band models (before, it showed no client). Exact names such as `5G-2` still select a single radio.

## 0.6.1

- Fixed the translation files of the certificate repair so that Home Assistant's validation (hassfest) passes; nothing else changes. This is the version to install: 0.6.0 was tagged but never offered.

## 0.6.0

- Firewall and DHCP: new sensors for the firewall rules (a count, with the rule table and the default policy as attributes), the DHCP leases and the DHCP reservations, and one pool-usage percentage per DHCP network that has its server on. The three lists name devices and addresses, so they are **disabled by default** and kept out of the history: enable them in the entity settings when you want them. They are read every five minutes, and only if the router offers the APIs.
- Events: a *New client* entity fires when a device joins the network for the first time (name, address, connection, and whether its MAC address is a private one), and a *Router changes* entity fires when the firewall rules or the default policy change. The last state is stored, so a change made while Home Assistant was off is reported once it is back; what is already there at the first start is never reported.
- Repairs (warnings, read only): auto block switched off, and a firewall whose default policy lets the Internet into your local network. Reaching the SRM interface itself from the Internet is not flagged here: the admin-interface warning already covers it and some people do it on purpose. A repair stays while its setting is unknown and goes once it is safe; you can ignore one.
- Router certificate: SRM's own certificate cannot be verified, so connections stay unchecked as before, but the fingerprint seen when you add the router (or on first start for existing ones) is now remembered, and a repair warns you if it changes, with a button to trust the new one. Nothing ever stops working because of it.
- New routers are named after their model (for example *RT2600ac*) instead of their IP address, so entities read "RT2600ac Port LAN 1". Routers already set up keep their name and entity IDs. Three more list sensors start disabled on new installs: the Wi-Fi block list, the custom MAC filters and the blocked devices (the Access card hides those tiles until you enable them); entities already created are not touched.
- Maintenance: `sensor.py` is split into one module per topic (no change in behaviour: every entity has the same value, attributes and defaults as before), and a pytest suite now sets the integration up in a real Home Assistant, in CI.

## 0.5.30

- Privacy: lists and personal attributes no longer go into the Home Assistant history database: the sites flagged by Safe Access, the MAC filter profiles, the BSSID and SSIDs, and the router's DDNS names (they stay readable as live state, the cards are unchanged). Device trackers now record only where the client was (connection, band, router node); the Wi-Fi name, signal, rates and parental-control flag are live only. Values recorded by earlier versions stay until Home Assistant purges its history.
- A new test (`tests/test_privacy.py`, run in CI) fails when a list or personal attribute is added without being kept out of the history.

## 0.5.29

- Sign-out: the router answers the logout without a "data" field, which the library reported as an error; it is now treated as the success it is (nothing changes for the session, the debug log is just cleaner).

## 0.5.28

- The integration now signs out of the router (`SYNO.API.Auth` Logout) when it is reloaded, removed, or Home Assistant stops, and after the connection test in the setup form. Before, every reload or restart left a session open on the router (reported with 35 of them piling up).
- Threat prevention card: admin sign-ins older than the session lifetime (12 h) are dimmed and tagged "expired", and the new `hide_expired_sessions` option (visual editor too) hides them.

## 0.5.27

- The Router card now shows the CPU and memory usage of each satellite in its Wi-Fi access points tiles (the sensors existed since 0.5.24 but were not on the card).

## 0.5.26

- Documentation: the screenshots in the README now use full URLs, so they show in the Home Assistant marketplace (it does not resolve relative image paths).

## 0.5.25

- The admin sessions sensor is now called "Admin sign-in history": SRM only reports a history of sign-ins (no open/closed state), so it never showed the sessions really open. Records dated 1970 (unset) are ignored, which also stops the "admin session from the Internet" warning from firing on them. The entity ID is unchanged.
- The Threat prevention card has a `show_admin_sessions` option (visual editor too) to hide the list of admin sign-ins; the count tile stays.
- CPU and memory usage (%) are now also shown for each satellite of a mesh ("CPU usage (node N)", "Memory usage (node N)"); the main router keeps its own sensors. Swap is only reported for the main router.
- The Router card has a `show_unlinked_ports` option (visual editor too): `false` hides the Ethernet ports with no link, handy for satellites with few cabled ports.
- The Wi-Fi network sensors carry a `by_band` attribute (clients and rates per band), and the Router card has a `networks_by_band` option (visual editor too) to show one tile per Wi-Fi network and band, for example "IOT · 2.4G" and "IOT · 5G".
- Fixed: the Router card no longer shows one empty card per client tracker since the trackers got their own device in 0.5.24.
- New card `synology-srm-trackers-card`: lists the clients followed as device trackers (name, IP, MAC, online or not), online first. `show_offline: false` hides the offline ones.

## 0.5.24

- Home Assistant 2026.11 and later: each client tracker now has its own device (identified by the client's MAC address and named after the client), which removes the warning that device trackers without device info will stop working in 2028.11. Older Home Assistant versions are left as they were.
- A tracker you stop following is removed together with its device when nothing else uses it, and the unique ID no longer gets in the way of cleaning up trackers on 2026.11.
- A client's device can be deleted from the UI; the router's own device cannot.

## 0.5.23

- New action `synology_srm_plus.check_parallel` (Developer tools > Actions): a read-only test, about ten seconds long, that asks the router three different questions at the same time, with and without the fix of 0.5.21, and counts the answers that belong to another question. On a RT2600ac, the library alone returned about one answer in ten that was another call's answer; with the fix, none. Paste its result when asking for help.

## 0.5.22

- Wi-Fi networks: new sensors per Wi-Fi network (the SRM profile, for example *IOT*): number of clients (with the bands and SSIDs in use) and download/upload traffic.
- Router card: the client traffic is shown in two sections, per connection (Total, Wired, Wi-Fi bands) and per Wi-Fi network. New option `traffic_by` (`both` by default, `bands` or `networks`).
- Clients card: two rows of filters that combine, per connection (band, wired, offline) and per Wi-Fi network, with counts that follow the other filter. New option `filter_by` (`both` by default, `connection` or `network`). Search also matches the network name.
- Visual editors for the five cards (title, router, and the options of each card).
- External address: only a valid address of the right family is shown. `0:0:0:0:0:0:0:0`, a MAC address, a link-local address or a non-global IPv6 now give *unknown* instead of a wrong value.
- Fixed in the clients card: clients listed twice and a "Wi-Fi undefined" chip when the per-network sensors were present.

## 0.5.21

- Fixed mixed-up answers from the router: the `synology-srm` library shares one parameters dictionary between all calls, so calls made at the same time sent each other's API, method and version and received the wrong payload (for example the external IP answering with the DDNS record, or the threat statistics with the sensor settings). Each call now has its own parameters. This was most visible on routers with several nodes.
- Threat statistics: if an answer lacks its data, the call is asked again alone and then with the other API versions the router lists; what was tried is reported once in the log and in the diagnostics.
- External IP: the answer is also read when the router wraps the list in `{records: [...]}`, and the address of the WAN connection is used when the external-IP service gives none.
- Router card: the ports are grouped per router, with the router's name as a sub-heading when there are several. A small line at the bottom shows the version of the cards and how many nodes and ports they received.
- New action `synology_srm_plus.debug_report`: a short text report (versions, routers, ports, external address, threat statistics, storage, entities without a value) with no names, addresses or MAC addresses, to paste when asking for help. The same report, the API versions and the state of the main entities are in the diagnostics file; addresses and entity ids are not reported there.

## 0.5.20

- Router card: fixed an empty extra *Router* card shown above the real one (introduced in 0.5.17). It came from device trackers, which belong to no router device and are now ignored.

## 0.5.20

- Cards: they are now loaded through a small self-healing loader (as in the Skolengo integration). On Firefox the cards could stay on "Configuration error" until a manual refresh; the loader re-imports the cards, retries if the elements are still missing and asks Lovelace to rebuild the cards left in error. The existing Lovelace resource is migrated automatically.

## 0.5.19

- Router card: with several router nodes (mesh), the ports of the main router are no longer mixed with those of the others; each other node shows its own ports in its tile. Tiles without a value (for example the external IP of a secondary router) are hidden.

## 0.5.18

- Clients card: the cable icon of wired clients is now coloured like the Wi-Fi signal bars (green from 1 Gbit/s, yellow at 100 Mbit/s, red below).

## 0.5.17

- Safe Access: the profile of a network, which SRM names `$lbr0$`, `$lbr2$`..., now takes the name of that network (for example *Primary Network*), read from the router's local networks. Entity ids are unchanged.
- Router card: with several routers it now shows one card per router (it mixed their ports, storage and addresses, and could pick a secondary router that has no external IP). A router without storage no longer shows 0 %.
- External IP: if no `WAN` entry carries an address, any entry that has one is used.

## 0.5.16

- Wired clients: the router's live traffic list is empty on the first call after a pause (it only fills while being asked), so an empty answer is now asked again after two seconds.

## 0.5.15

- Wired clients now have a download / upload rate (it was always 0): SRM gives none for them in the device list, so it is read from the router's live traffic, which only lists the devices that moved data during the last second.

## 0.5.14

- *Explore API* service (filter `Traffic`): also logs the live traffic of each client by name.

## 0.5.13

- *Explore API* service: with the filter `Traffic`, it now also probes per-device traffic calls with parameters, to find where the rate of wired clients (always 0 today) can be read.

## 0.5.12

- After the first install, a notification invites you to reload the page without cache so the dashboard cards show up (also documented in the README).

## 0.5.11

- Documentation: the install section now starts with searching *Synology SRM Plus* in HACS, now that the integration is in the default catalog.

## 0.5.10

- The connection settings (host, account, password, port, HTTPS) can now be changed with *Reconfigure* on the integration, without deleting and re-adding it. Entities and history are kept. Leave the password empty to keep the current one.

## 0.5.9

- *Router* card: new *Wi-Fi access points* section for the other router nodes (a repeater such as the MR2200ac): status, model, firmware, uptime, connected devices and throughput. The main router's tiles now always use node 0, whatever the order of the entities.

## 0.5.8

- *Access control* card: new option `show_blocked_ips: false` hides the list of blocked IP addresses and keeps only their number (useful when the router blocks tens of thousands). The list is still shown by default.

## 0.5.7

- New option **Use Safe Access** (*Configure* on the integration, on by default). Turned off, the Safe Access calls are no longer made and the Safe Access entities are deleted, for routers that do not use parental control.

## 0.5.6

- Privacy: the account, password and session id (sent by SRM as URL parameters) are scrubbed from error messages and from the `urllib3` debug logs; a failed login no longer logs a traceback.
- The diagnostics file now masks IP addresses, MAC addresses (also as dictionary keys), names, SSIDs and secrets everywhere, not only under a few keys; the explore log also masks account, user, host and SSID names.

## 0.5.5

- A call that fails while others run is retried once, alone, before being reported (the router can answer a busy request with an incomplete payload).
- The router is queried on a few threads: setup and updates are much faster (the first refresh took about a minute, which delayed Home Assistant's start).
- New *Access control* card (blocked IPs with the auto-block settings, Wi-Fi block list, custom MAC filters, blocked devices), split from the *Threat prevention* card.
- Wi-Fi MAC filtering sensors renamed to what SRM calls them: *Wi-Fi system block list* (applies to every SSID and takes precedence over custom filters; also holds the devices blocked by broadcast-storm prevention, whose settings are attributes) and *Custom MAC filters*.
- *Blocked IP addresses*: the auto-block settings (enabled, failed attempts, window, expiry) and the blocked addresses are now attributes of the sensor.

## 0.5.4

- MAC filtering (read-only): number of filter profiles, devices in the filter list, whether each Wi-Fi network uses a filter, and the devices the router blocks. Shown in the threat prevention card.
- The Wi-Fi network settings are reduced to harmless fields before being stored (the raw payload holds the Wi-Fi passwords).

## 0.5.3

- Cards: rates and Safe Access times are now read in the unit Home Assistant shows them in (Mbit/s, hours). Before, the router throughput, the client traffic tiles and the Safe Access total could be far too small.
- Safe Access: a device belongs to a single profile.

## 0.5.2

- Safe Access: the devices of each profile (online state, IP, internet time) as an attribute and in the card (click a profile to expand); each client shows its Safe Access profile.

## 0.5.1

- USB disk usage and blocked IPs now work: some DSM APIs live behind another endpoint than `entry.cgi`, which is read from the router's API list.
- A failing API call is logged as a warning once, then at debug level.

## 0.5.0

- Real router throughput, per-band throughput, connected devices and router status (from the mesh node APIs).
- Ethernet ports: link state and speed (WAN and each LAN port).
- USB disk usage (%, used, total).
- Security: threat events (24 h / 7 days), new devices, admin sessions, blocked IPs, port forwarding rules, threat protection, and warnings when the admin interface is reachable from the Internet or an admin session comes from outside.
- Safe Access (parental control): per profile internet time, status, "blocked now" and active filters.
- Wi-Fi channel sensors now carry the channel width, transmit power and mode.
- Offline clients with their last connection (kept across restarts).
- New *Threat prevention* and *Safe Access* dashboard cards (two separate cards); the router and clients cards show the new data; clients can be sorted by IP and last seen.
- `explore_api` now masks secrets, MAC addresses and public IPs in the log.
- Presence tracking: choose which clients get a presence entity; unselected ones are removed (no ghost entities).
- Brand icon, English and French README, validation workflow (hassfest + HACS), MIT license.

## 0.4.x

- Client details as attributes of the connection sensors, optional per-client presence entities, router and clients dashboard cards loaded as a Lovelace resource.
- `explore_api` service, diagnostics download.

## 0.1 – 0.3

- First versions: CPU, memory, network, Wi-Fi, storage and client sensors.
