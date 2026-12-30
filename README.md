# ScaleEV for Home Assistant

Start a [ScaleEV](https://scaletech.xyz)-powered charging session automatically when you plug in. Set up entirely from the Home Assistant UI.

> Unofficial. Built on the web app's HTTP API, which may change without notice. Not affiliated with ScaleEV or any charging network.

## What it does
1. Your vehicle's **charge cable connected** sensor turns on while the vehicle is **near the charging location**. ScaleEV provides the location's coordinates, so no zone is needed; the default radius is 150 m.
2. The integration logs in, requests a remote start for your chosen station and connector, and targets the energy you configured.
3. **First session only:** ScaleEV returns a Stripe checkout link. You get a notification with a **Pay now** button, and the integration waits (default 10 minutes) for the payment hold to be authorized.
4. You get a notification when charging starts, or when it fails or times out.

## Install
**HACS (recommended):** HACS → ⋮ → *Custom repositories* → add `https://github.com/elvinzhou/ha-scaleev` as an *Integration* → install **ScaleEV** → restart Home Assistant.

**Manual:** copy `custom_components/scaleev` into your Home Assistant `custom_components` folder and restart.

## Set up
Settings → Devices & services → **Add integration** → **ScaleEV**, then:
1. **Link:** paste any link from your charging network's web app (for example `https://yournetwork.scaleev.scaletech.xyz/map`). If the API address can't be worked out from the link, enter it in the optional field.
2. **Log in** with your ScaleEV account.
3. **Pick** the location, station and connector from lists.

**QR-access-only properties:** some properties don't list their chargers to drivers and only work from the link on the charger's QR code (for example `https://yournetwork.scaleev.scaletech.xyz/stations/qr/AB1234`). Paste that link in step 1 instead and setup uses it to find the charger, skipping the lists. If your account lists no locations, setup asks for the QR link, or the charger's serial number, after you log in. If ScaleEV doesn't give coordinates for a QR charger, you'll be asked to pick a zone.
4. **Settings:** target energy, cable sensor, vehicle tracker, radius, notify action and payment timeout. A zone is optional. Set the target to your vehicle's **usable battery capacity** so the session isn't cut short.

Change any of the settings later with the integration's **Configure** button. Add the integration again for a second station or vehicle.

**Zone override:** if you'd rather define the area yourself, or your vehicle tracker has no GPS position (for example a router-based tracker), pick a zone in the settings. A chosen zone is used instead of the location's coordinates. If ScaleEV doesn't provide coordinates for a location, a zone is required.

## Entities
| Entity | What it is |
| --- | --- |
| Button *Start charging* | Start a session now, ignoring the cable sensor, location and charging hours |
| Switch *Auto-start on plug-in* | Turn automatic starting on or off |
| Sensor *Connector status* | OCPP status of your connector (e.g. `Available`, `Preparing`, `Charging`) |
| Sensors *Session status / energy / cost* | The live session, when there is one |
| Sensor *Start status* | What the last start attempt did, and why a plug-in was skipped (vehicle not at the charger, already charging, waiting for charging hours, payment not completed, ...) |
| Sensor *Start detail* | The specifics behind *Start status*: for example the vehicle's position, its distance from the charger and the radius |

## Time-of-use rates
**Recommended: let the vehicle do the waiting.** Leave the charging hours empty, so the session starts and you pay as soon as you plug in, and set scheduled charging in the vehicle (for a Tesla, *Schedule* on the charging screen) to the off-peak time. The session stays open and the vehicle only draws power from then on. This has been confirmed to work on a network without idle fees; check your network's idle fee before relying on it.

**If your vehicle can't delay charging,** set **Only start charging from** and **until** in the settings (for example 21:00 and 06:00; a range across midnight is fine):

- Plug in outside those hours and *Start status* shows **Waiting for charging hours**. The start happens automatically at the first time, as long as the car is still plugged in at the charger.
- Plug in during those hours and it starts straight away.
- If payment is needed, the notification is sent when the start happens, not when you plug in. It contains the checkout link and a second **start link** that never expires: open it whenever you are ready and it starts a session and takes you to a fresh payment page.
- The **Start charging** button ignores the hours. A session that has started is not stopped when the hours end; limit it with the target energy.

### The start link
The link looks like `https://your-home-assistant/api/scaleev/start/<long code>` and uses the address under Settings → System → Network, so set your external URL there if you want it to work away from home. It works without logging in to Home Assistant, which is what lets it open from an email: anyone who has the link can start a session on your charger, so treat it like a password. It changes when your ScaleEV password changes.

## Notifications
The **Notify action** setting accepts any Home Assistant notify action or notify entity, not just the companion app:

- **Companion app** (`notify.mobile_app_...`): a push notification with a **Pay now** button.
- **ntfy** (a notify entity from Home Assistant's [ntfy integration](https://www.home-assistant.io/integrations/ntfy/)): a push with a **Pay now** button, tapping the notification also opens checkout, and the notification is dismissed once payment is done. Add the integration with your ntfy server (the public `ntfy.sh` works), add a topic, subscribe to it in the ntfy app, and pick the topic's notify entity here. On the public server the topic name is the only secret, so let the integration generate a random one.
- **Anything else**, such as email ([SMTP](https://www.home-assistant.io/integrations/smtp/)), Telegram, Pushover or Signal: a plain message with the checkout link in the text. Email sent through the SMTP integration is formatted (HTML, with a **Pay now** button) and includes a plain-text version. Set that integration up in Home Assistant first, then pick it here.
- If the action can't be found or fails, the message appears in Home Assistant's own notifications (the bell icon) with a **Pay now** link.

## Troubleshooting
If plugging in does nothing, look at the **Start status** sensor first: it says whether the plug-in was seen and why it was skipped, and **Start detail** gives the numbers behind it. Skipped and failed starts are also written to the Home Assistant log (Settings → System → Logs) as warnings from `custom_components.scaleev`, with the same reason.

A plug-in is seen in either of two ways, and each plug-in gets one automatic attempt:

- the cable sensor changes from `off` to `on`; or
- the cable sensor is `on` and **Connector status** is `Preparing` (the charger itself reports a car connected and waiting). This covers vehicle integrations that poll slowly and never show the change, for example when you arrive straight from another charger.

Both depend on polling. ScaleEV is checked every 2 minutes; your vehicle's integration polls on its own schedule, and some don't poll a sleeping car at all (Tesla Fleet polls every 10 minutes and skips a sleeping car). If the vehicle's last reported position is from before the plug-in, *Start status* shows **Waiting for vehicle location** and the start goes ahead as soon as the tracker reports again; after 20 minutes without a report the old position is used. When the charger reports a plug-in, the integration asks Home Assistant to refresh the cable sensor and tracker straight away.

**Vehicle wake button (Tesla Fleet and similar):** a refresh can't update a sleeping car. Pick the car's **Wake** button in the settings and it is pressed when the charger reports a plug-in, so the location and cable status arrive within a minute or so. Waking the car may count against your vehicle API usage. The **Start charging** button always works immediately.

## Limitations
- **Cards can't be linked through the API.** The first session needs a one-time Stripe checkout (the **Pay now** notification). Whether a second session skips checkout depends on ScaleEV; please open an issue if it doesn't for you.
- There is no stop command yet. Stop sessions in the ScaleEV app.
- Your ScaleEV password is stored in Home Assistant's config-entry storage, like other integrations' credentials.
- If your password changes, Home Assistant will ask you to re-enter it.

## Contributing and releases
Open a pull request; don't push to `main`. PR titles must be [conventional commits](https://www.conventionalcommits.org/) and PRs are squash-merged, because the title decides the next version:

| Title | Release |
| --- | --- |
| `fix: ...` | patch (0.1.0 -> 0.1.1) |
| `feat: ...` | minor (0.1.0 -> 0.2.0) |
| `feat!: ...` or a `BREAKING CHANGE:` footer | minor while below 1.0, major after |
| `docs:`, `test:`, `ci:`, `chore:`, `refactor:` | no release |

On merge to `main`, a workflow looks at the commits since the last tag and, if any are releasable, publishes the next version as a GitHub release (tag, generated notes and a `scaleev.zip` that HACS installs). There is no version-bump commit or PR; the version is written into the zip.

## Development
```bash
pip install -r requirements_test.txt
pytest
```
Tests run the config flow and the start sequence against a mocked API. Never commit browser HAR captures; they contain credentials (`*.har` is git-ignored).

## License
MIT - see [LICENSE](LICENSE).
