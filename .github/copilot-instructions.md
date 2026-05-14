# Copilot Instructions

## Build, Lint & Test

```bash
# Install dependencies
pip install -r requirements.txt

# Lint and auto-fix
scripts/lint
# or manually:
python3 -m ruff format .
python3 -m ruff check . --fix

# Lint check only (no fix, as used in CI)
python3 -m ruff check .
python3 -m ruff format . --check

# Run Home Assistant locally with the integration loaded
scripts/develop
```

No automated test suite exists yet (`requirements_test.txt` lists pytest but there are no test files).

## Architecture

This is a **Home Assistant custom integration** for Neverdark fireplaces. It follows the standard HA integration pattern:

- **`manifest.json`** — declares domain (`neverdark`), requirements (`aioneverdark==0.3.0`), `iot_class: local_polling`, `config_flow: true`
- **`__init__.py`** — entry point; creates `NeverdarkCoordinator`, stores it in `entry.runtime_data`, and forwards setup to `PLATFORMS = [Platform.SENSOR]`
- **`coordinator.py`** — `NeverdarkCoordinator(DataUpdateCoordinator[FireplaceStats])` polls the device every 5 seconds via `aioneverdark.NeverdarkClient`. On first setup (`_async_setup`), fetches `FireplaceInfo` once; on each poll (`_async_update_data`), fetches `FireplaceStats`
- **`entity.py`** — `NeverdarkDeviceEntity(CoordinatorEntity)` base class; exposes `self.device` (→ `coordinator.info: FireplaceInfo`) and `self.stats` (→ `coordinator.stats: FireplaceStats`); sets `DeviceInfo` using `dev_id` as identifier
- **`sensor.py`** — defines `NeverdarkSensorEntityDescription` (extends `SensorEntityDescription` with `info_fn` and `stats_fn` lambdas); `NeverdarkInfoSensor` reads from `coordinator.info`, `NeverdarkStateSensor` reads from `coordinator.stats`
- **`config_flow.py`** — single `async_step_user` step that asks for an IP address, validates connectivity via `NeverdarkClient`, and uses `dev_id` as the unique ID
- **`translations/en.json`** — UI strings for the config flow

The `custom_components/` directory is added to `PYTHONPATH` so HA can discover the integration when running locally (see `scripts/develop`).

## Key Conventions

- **`NeverdarkConfigEntry`** is a type alias `ConfigEntry[NeverdarkCoordinator]`; use it as the `entry` type everywhere instead of bare `ConfigEntry`
- **Sensor split**: static device info (MAC, WiFi SSID) uses `INFOSENSORS` + `NeverdarkInfoSensor`; dynamic state (fuel, temperature) uses `STATESENSORS` + `NeverdarkStateSensor`. Add new sensors to the appropriate tuple with a lambda for `info_fn` or `stats_fn`
- **Unique IDs**: entity unique IDs follow the pattern `{dev_id}_{description.key}`; the device registry identifier is `(DOMAIN, dev_id)`
- **Logging**: use the module-level `LOGGER = logging.getLogger(__package__)` from `const.py`, not `logging.getLogger(__name__)`
- **Ruff** is the only linter/formatter (targets Python 3.14); Black is not used despite the CONTRIBUTING.md mention
- **CI validates** with `hassfest` (HA integration structure) and `hacs` (HACS compatibility) on every push/PR to `main`
- When adding a new platform, add it to `PLATFORMS` in `__init__.py` and create the corresponding `<platform>.py` file following the same `async_setup_entry` + entity class pattern
