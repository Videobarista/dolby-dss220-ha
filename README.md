# Dolby DSS220 for Home Assistant

⭐ **Using or liking this integration? Give it a star on [GitHub](https://github.com/Videobarista/dolby-dss220-ha)**, it helps others find it.

[![Release](https://img.shields.io/github/v/release/Videobarista/dolby-dss220-ha?sort=semver)](https://github.com/Videobarista/dolby-dss220-ha/releases)
[![Ruff](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/ruff.yml/badge.svg?branch=main)](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/ruff.yml)
[![hassfest](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/hassfest.yml/badge.svg?branch=main)](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/hassfest.yml)
[![Marketplace](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/hacs.yml/badge.svg?branch=main)](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/hacs.yml)
[![CodeQL](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/codeql.yml)
[![Tests](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/tests.yml)
[![Local only](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/local-only.yml/badge.svg?branch=main)](https://github.com/Videobarista/dolby-dss220-ha/actions/workflows/local-only.yml)
[![IoT class](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FVideobarista%2Fdolby-dss220-ha%2Fmain%2Fcustom_components%2Fdolby_dss220%2Fmanifest.json&query=%24.iot_class&label=IoT%20class&color=41BDF5)](#local-only)
[![Quality scale: Gold (aligned)](https://img.shields.io/badge/quality%20scale-Gold%20(aligned)-ffd700.svg)](#quality-scale)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Videobarista&repository=dolby-dss220-ha&category=integration)
<!-- ha-marketplace:exclude-end -->

Home Assistant custom integration for the **Dolby DSS200 / DSS220 Show Store** cinema server, with
its media block (for example a CAT745 IMB). See what is playing, which show and clip, how long is
left, and run the show from your dashboards and automations: play, pause, choose a show, switch
the media block to HDMI, close the douser, set the fader.

It uses the server's own **SMI web services** (Show Management Interface): SOAP over HTTP on
**TCP port 8080**, the documented interface theatre management systems use. No cloud, no web
interface scraping, no TMS in between.

> This is an independent community project. It is **not affiliated with, endorsed by, sponsored by
> or supported by** Dolby Laboratories. See [Disclaimer](#disclaimer).

## Supported devices

| Device | Status |
| --- | --- |
| Dolby DSS220 with CAT745 IMB, server software 4.9.5 | Developed against; the connection and reading the input are confirmed on this combination |
| Dolby DSS200 / DSS200i / DSS220 with server software 4.8 or 4.9 | Expected to work: same SMI web services |
| Older 4.x software | May lack some operations; the entities for those stay unavailable |
| Dolby DSL100 / DSL200 Show Library, DSS100 / DSP100 | Not supported |
| Dolby IMS1000 / IMS2000 / IMS3000 | Not supported (other protocol; see [dolby-ims3000-ha](https://github.com/Videobarista/dolby-ims3000-ha)) |

The integration is built from the WSDL and XSD schemas the server publishes itself. Volume, mute,
douser and lamp are passed on by the server to the cinema processor and projector it is set up to
control, so they work when the server itself can control them.

**What has been checked on real hardware so far:** connecting to a DSS220 with a CAT745 and
reading the selected input. Everything else (playback control, seeking, show and clip names,
volume, mute, douser, lamp, alarms and the clock) follows the server's published schemas and is
covered by automated tests, but has not yet been confirmed on a running server. Reports from your
own installation are welcome in the issues.

## Supported functions

| Entity | Type | What it does |
| --- | --- | --- |
| Server | `media_player` | Play, pause, stop, next/previous clip, seek, show selection (source), volume and mute |
| Input | `select` | Media block input: Server, HDMI 1, HDMI 2 (HD-SDI appears when the server reports it) |
| Schedule mode | `select` | Full automatic, select automatic or manual (configuration) |
| Douser closed | `switch` | Douser of the projector: on = closed |
| Lamp | `switch` | Lamp (light) of the projector |
| Transport state | `sensor` | Ready, playing, paused, stopped, unavailable, ... |
| Current show | `sensor` | Name of the selected show (SPL), with its ID as attribute |
| Current clip | `sensor` | Name of the clip (CPL) that is playing, with ID and position in the show |
| Clip remaining / Show remaining | `sensor` | Remaining time in seconds |
| Clip timecode / Show timecode | `sensor` | `HH:MM:SS / HH:MM:SS` (disabled by default) |
| Active alarms | `sensor` | Number of alarms of the server and its components, with the list as attribute (diagnostic) |
| Clock offset | `sensor` | Server clock minus Home Assistant clock, with the server time zone (diagnostic) |
| Response time | `sensor` | Duration of the playback state request (diagnostic, disabled by default) |
| Last seen | `sensor` | When the server last answered (diagnostic) |

The media player shows the **clip** as title, with its position and duration, and the **show** as
playlist and source. The source list contains the playable shows; a show that misses a KDM or
content is left out.

| Server transport state | Media player state |
| --- | --- |
| Playing | playing |
| Paused | paused |
| Selecting, seeking, recovering, late | buffering |
| Ready, stopped, unselected | idle |
| Unavailable (media block not ready) | idle (the transport state sensor shows `unavailable`) |
| Server does not answer | off |

To enable an entity that is disabled by default: Settings → Devices & services → Dolby DSS220 →
the device → the entity → settings → **Enabled**.

### Control is opt-in

The integration starts **read-only**. Switch on **Allow control** while adding the server or later
in the integration options to use play, pause, show selection, input, volume, douser and lamp.
While it is off, every command is refused, also when it comes from an automation or script.

### Switched off is not an error

A cinema server is often switched off for the night. An unreachable server does not make the
setup fail: the media player shows **off**, the other entities become unavailable and everything
returns on its own once the server answers again.

## Use cases

- **Screening room or home cinema**: house lights, curtains and the room's audio follow the show,
  and the dashboard shows what plays and how long is left.
- **Small cinema without a TMS**: start the right show from a phone or a wall tablet, and get a
  notification when a show nears its end or the server reports an alarm.
- **Presentations and events**: one button puts the media block on HDMI for a laptop and opens the
  douser, another puts it back on the server for the next screening.
- **Quality control and festivals**: keep an eye on several auditoriums at once, including the
  server clocks, which decide when scheduled shows start.

## Examples

Entity IDs depend on the name of the device and the language of Home Assistant when the
integration was added; check yours under Settings → Devices & services → Dolby DSS220. The
examples use the IDs of an English installation. Commands need **Allow control**.

### House lights down when the show plays

```yaml
automation:
  - alias: "Cinema: house lights follow the show"
    triggers:
      - trigger: state
        entity_id: media_player.dolby_dss220
        to: playing
        id: playing
      - trigger: state
        entity_id: media_player.dolby_dss220
        from: playing
        to: [idle, paused]
        id: stopped
    actions:
      - choose:
          - conditions:
              - condition: trigger
                id: playing
            sequence:
              - action: light.turn_on
                target:
                  entity_id: light.auditorium
                data:
                  brightness_pct: 5
                  transition: 10
        default:
          - action: light.turn_on
            target:
              entity_id: light.auditorium
            data:
              brightness_pct: 80
              transition: 5
```

### Five minutes left

```yaml
automation:
  - alias: "Cinema: show ends in 5 minutes"
    triggers:
      - trigger: numeric_state
        entity_id: sensor.dolby_dss220_show_remaining
        below: 300
    conditions:
      - condition: state
        entity_id: media_player.dolby_dss220
        state: playing
    actions:
      - action: notify.notify
        data:
          message: >-
            {{ state_attr('media_player.dolby_dss220', 'media_playlist') }} ends in 5 minutes.
```

### Start a show

```yaml
script:
  cinema_start_show:
    alias: "Cinema: start the evening show"
    sequence:
      - action: media_player.select_source
        target:
          entity_id: media_player.dolby_dss220
        data:
          source: "Evening show"
      - wait_for_trigger:
          - trigger: state
            entity_id: sensor.dolby_dss220_transport_state
            to: ready
        timeout: "00:01:00"
        continue_on_timeout: false
      - action: media_player.media_play
        target:
          entity_id: media_player.dolby_dss220
```

### Laptop on HDMI 1 for a presentation

```yaml
script:
  cinema_presentation:
    alias: "Cinema: laptop on HDMI 1"
    sequence:
      - action: select.select_option
        target:
          entity_id: select.dolby_dss220_input
        data:
          option: hdmi_1
      - action: switch.turn_off
        target:
          entity_id: switch.dolby_dss220_douser_closed
```

### Notify on a server alarm

```yaml
automation:
  - alias: "Cinema: server alarm"
    triggers:
      - trigger: numeric_state
        entity_id: sensor.dolby_dss220_active_alarms
        above: 0
    actions:
      - action: notify.notify
        data:
          message: >-
            Dolby DSS: {{ state_attr('sensor.dolby_dss220_active_alarms', 'alarms') | join(', ') }}
```

## How data is updated

The integration polls the server over one HTTP connection at a time:

| Every | What |
| --- | --- |
| 5 seconds | Transport state, positions, selected show and clip, input |
| 30 seconds | Schedule mode, volume, mute, douser, lamp |
| 5 minutes | Identity, components and alarms, show list, clock and time zone |

A newly selected show that is not yet in the show list triggers one extra show list request.
Clip names are cached. After every command everything is read again at once. A server that does
not answer is tried once per 5 seconds, and comes back on its own.

## Repairs

The integration raises a repair issue (Settings → System → Repairs) when:

- **A different server answers at the configured address.** The server reports another UUID than
  the one the entry was set up for, for instance after an address change in another auditorium.
  Home Assistant then stops reading and controlling it, so a show in another auditorium cannot be
  started or stopped by mistake. Fix it with **Reconfigure** (new address of your own server), or
  delete the entry and add the server again if it was replaced. The issue disappears once the
  expected server answers again.
- **The server clock is more than 5 minutes off.** The server uses its clock for its schedule and
  logs. Set the time on the server, for instance with an NTP server in the `config` console. The
  issue disappears once the clock is within 5 minutes.

## Installation

### Before you start

- Home Assistant 2025.10 or newer, with network access to **TCP 8080** of the server.
- The web services listen on the server's **management network**. On a server without a theatre
  network (only the auditorium port in use), set it to the auditorium network: log in on the
  console as `config`, open the advanced options, set **Management network** to **Auditorium**
  and reboot. Without that, port 8080 does not answer on the auditorium address.
- The auditorium network of a DSS is fixed by Dolby (for example 192.168.1.129/25) and has no
  default gateway. If Home Assistant is in another subnet, give the server a gateway in its own
  subnet (also in the `config` console) and let your router pass Home Assistant's traffic to
  TCP 8080, or put Home Assistant in that subnet, for instance with a dedicated VLAN.

<!-- ha-marketplace:exclude-start -->
### Marketplace (custom repository)

1. Use the **Open in the Marketplace** button above, or add this repository by hand (Home
   Assistant 2026.11 or newer): Settings → Marketplace → **Add from link** → enter
   `Videobarista/dolby-dss220-ha` → **Add**. If asked for the type, choose **Integration**.
2. Install it. If Home Assistant asks for a restart (a repair under Settings → System → Repairs),
   restart.

### Manual

Copy `custom_components/dolby_dss220` to the `custom_components` folder of your Home Assistant
configuration and restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

Once installed, add the server under Settings → Devices & services → Add integration →
**Dolby DSS220**.

## Configuration

### Setup form

| Field | Default | Description |
| --- | --- | --- |
| Host | | IP address or host name of the server, for example `192.168.1.129`. No `http://` and no path. |
| Port | `8080` | Port of the SMI web services. Only change it if your server uses another port. |
| Allow control | off | Allow Home Assistant to change playback, show, input, volume, douser and lamp. When off, the integration only reads. |

Home Assistant checks the connection before it saves. The server is identified by the UUID it
reports, so it is not added twice.

### Options

Settings → Devices & services → Dolby DSS220 → **Configure**:

| Option | Default | Description |
| --- | --- | --- |
| Allow control | off | As in the setup form. Takes effect at the next poll, without a restart. |

### Reconfigure

Choose **Reconfigure** on the entry to change the host or port. The new address must belong to
the same server; a different server is refused, so an entry never silently changes auditorium.

## Known limitations

- **No discovery.** A DSS has a fixed address and does not announce itself in a way Home
  Assistant can find, so it is added by its address.
- **Volume, mute, douser and lamp** go through the server to the cinema processor and projector
  it is set up to control. Without such a device configured, the server answers with a fault and
  the entity becomes unavailable (the media player then offers no volume controls). Dolby fixed
  out-of-date lamp and douser states in server software 4.9.0.96.
- **Seeking** positions within the current clip. The server positions within the whole show, so
  the integration adds the start of the current clip in the show to the position you choose. It
  takes that start from the show and clip positions the server reports; while the server does not
  report them, seeking is not offered and nothing is sent, rather than a guessed position.
- **Changing the input** is only possible when the media block allows it; the server refuses it
  otherwise and Home Assistant shows its reason.
- **The show list** is read every 5 minutes. A show ingested in the meantime shows up in the source
  list at the next read, or at once after a command. Shows that are not playable (missing KDM or
  content) are not offered as source.
- **The schedule keeps running.** In full automatic schedule mode the server starts scheduled shows
  itself, whatever Home Assistant does. Show Manager and a TMS can still control the server too.
- **One device per server.** The media block and the devices the server controls are not separate
  devices in Home Assistant; their alarms appear on the server's alarm sensor.
- The SMI web services have no password and no encryption; see
  [Network security](#network-security).

## Troubleshooting

| Problem | What to check |
| --- | --- |
| "Cannot connect" while adding | The management network setting (see [Before you start](#before-you-start)), the gateway of the server, your router or firewall between the VLANs. From a computer in the same network, `http://<server>:8080/dcinema/ws/smi/v1/PlaybackControlService?wsdl` should open the description of the web service. |
| "The server answered, but not like a Dolby DSS" | The port belongs to another service. Use port 8080 of the server's management address. |
| Media player off while the server is on | Home Assistant cannot reach the server; check **Last seen** and the network as above. |
| No play, pause or input controls | **Allow control** is off (integration options). |
| Volume, douser or lamp unavailable | The server has no cinema processor or projector it can control for that function; the diagnostics list it under `unavailable_features`. |
| A command fails | The error shows the server's reason, for example a show that is not ready yet. |
| Repair "a different Dolby DSS answers" | See [Repairs](#repairs). |
| Repair about the server clock | Set an NTP server on the server; it needs a route to it. |

For more detail, turn on debug logging (Settings → Devices & services → Dolby DSS220 → **Enable
debug logging**), or in `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.dolby_dss220: debug
```

## Diagnostics

Settings → Devices & services → Dolby DSS220 → menu → **Download diagnostics** gives the state as
the integration sees it, the components the server reports and the requests the server answers
with a fault. The IP address and the identifiers of the server and its components are left out.
Of the properties the components report, only software versions and models are kept; the values
of all others (for example network addresses or serial numbers) are replaced by `**REDACTED**`.
So the file can be attached to an issue.

## Network security

The SMI web services (TCP 8080) have **no password and no encryption**. Anyone who can reach them
can start, stop and select shows, with or without Home Assistant. This integration cannot change
that; the network has to. A sensible setup:

- Put the server, its media block and the projector in a VLAN of their own.
- Allow only the Home Assistant host (with a fixed IP address) to reach the server on
  **TCP 8080**. Home Assistant needs nothing else from it.
- Allow an admin workstation to reach the web interface of the server only, preferably from a
  management VLAN.
- Block everything else towards the server from other networks. Besides port 8080 the server
  runs a web interface, SSH and SNMP, among others.
- Give the server no internet access and never forward any of its ports from the internet.
  Keep guest and office Wi-Fi out of this VLAN.

What the integration does on its side:

- It opens no ports, webhooks or listeners; it only connects out to the server.
- Control is off until you switch it on (see [Control is opt-in](#control-is-opt-in)).
- Every value sent to the server is validated against the server's own schema and XML-escaped.
- Every answer is size-limited (4 MB), parsed with `defusedxml` and has a time limit; redirects
  are not followed.
- It sends one request at a time, and an unreachable server is tried once per polling interval.
- A different server at the configured address is neither read nor controlled.
- Diagnostics leave out the IP address and the identifiers of the server and its components,
  and keep only the version and model properties they report.
- Every Home Assistant user, admin or not, can operate the server once control is on. Limit who
  has an account.

See [SECURITY.md](SECURITY.md) for reporting a vulnerability.

### Local only

The integration only talks to your server, never to the internet or any other service. Two
automated checks back the **Local only** badge:

- `scripts/check_local_only.py` (the badge's workflow) reads the manifest and the code: local IoT
  class, no cloud or webhook, no Python packages other than `defusedxml` (an XML parser without
  network code), no listeners or webhooks, connections only from `api.py`, and no hard-coded
  internet addresses. The only URLs in the code are the XML namespace names of the SOAP messages,
  which are identifiers and never contacted. Every address comes from your configuration.
- The tests run the real client against an in-memory HTTP session through setup, polling and a
  command, and check that every request goes to the SMI web services of the configured server.
  Real network access is blocked in the tests, so anything else would fail.

The **IoT class** badge shows the class declared in the manifest (`local_polling`: the integration
asks the server for its state over the local network).

This covers the integration itself; what Home Assistant does (for example its optional analytics)
is up to your Home Assistant settings.

## Removal

1. Go to **Settings → Devices & services** and open **Dolby DSS220**.
2. Open the menu (three dots) next to the server and choose **Delete**. Its repair issues go with it.
3. To remove the files as well: Settings → Marketplace → **Dolby DSS220** → three dots menu →
   **Uninstall**, or delete `custom_components/dolby_dss220` for a manual installation and
   restart Home Assistant.

Nothing is changed on the server itself.

## Quality scale

This integration is aligned with the **Gold** tier (and so Bronze and Silver) of the
[Home Assistant integration quality scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/).
Home Assistant only grades integrations that ship with Home Assistant itself, so this is a
self-assessment, not an official rating. The status per rule, with the reason for every
exemption, is recorded in
[`quality_scale.yaml`](custom_components/dolby_dss220/quality_scale.yaml).

Rules that do not apply here, in short:

- *test-before-setup*: a cinema server switched off for the night is a normal state, so the
  integration sets it up anyway and shows it as off.
- *discovery*: a DSS has a fixed address and does not announce itself.
- *reauthentication-flow*: the SMI web services have no password.
- *dynamic-devices* and *stale-devices*: one entry is one server and one device.

## Development

The tests use Home Assistant's own test package (`pytest-homeassistant`, on the same version as
Home Assistant) and run on every push; the workflow fails below 95 % coverage. They talk to an
in-memory server that answers with SOAP messages in the server's own format. To run them locally
(Python 3.14):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements_test.txt
pytest --cov --cov-report=term-missing
```

`python3 scripts/check_local_only.py` runs the local-only check on its own (standard library
only, nothing to install).

`tests/fixtures/` holds SOAP answers in the format of the server. `get_input_select.xml` was
captured from a DSS220 with a CAT745; the others follow the server's published schemas.

## Brand images

`custom_components/dolby_dss220/brand/` holds a plain, self-drawn cinema server icon. It is
deliberately generic: the Dolby marks belong to Dolby Laboratories and are not redistributed here.
Replace those files with your own if you have the right to use a manufacturer's artwork; see
`Brand/README.md` for the sizes.

## Disclaimer

This integration is an independent, community-made project. It is not affiliated with, endorsed
by, sponsored by or supported by Dolby Laboratories, Inc. or any of its subsidiaries. "Dolby",
"Show Store" and model names such as DSS200, DSS220 and CAT745 are trademarks of their respective
owners. They are used here only to describe which equipment the integration works with.

The integration is built from the interface the server publishes and provided as is, without
warranty of any kind (see the [license](LICENSE)). It starts, stops and selects shows and switches
the douser, lamp and inputs of real cinema equipment: check how it behaves on your own
installation before you rely on it during a screening. For help with the server itself, contact
Dolby or your dealer. Problems with this integration belong in this repository's issues, not with
them.

## License

MIT © 2026 Videobarista
