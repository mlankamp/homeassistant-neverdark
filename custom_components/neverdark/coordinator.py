"""NeverdarkCoordinator for Neverdark integration."""

from aioneverdark import (
    FireplaceInfo,
    FireplaceStats,
    NeverdarkApiError,
    NeverdarkClient,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_IP_ADDRESS
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, LOGGER, SCAN_INTERVAL

type NeverdarkConfigEntry = ConfigEntry[NeverdarkCoordinator]


class NeverdarkCoordinator(DataUpdateCoordinator[FireplaceStats]):
    """Class to manage fetching data from the Neverdark API."""

    def __init__(self, hass: HomeAssistant, config_entry: NeverdarkConfigEntry) -> None:
        """Initialize Arve coordinator."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
            always_update=True,
        )

        self.client = NeverdarkClient(
            self.config_entry.data[CONF_IP_ADDRESS],
            session=async_get_clientsession(hass),
        )

        self.stats: FireplaceStats | None = None
        self.info: FireplaceInfo | None = None

    async def _async_setup(self):
        """Set up the coordinator.

        This is the place to set up your coordinator,
        or to load data, that only needs to be loaded once.

        This method will be called automatically during
        coordinator.async_config_entry_first_refresh.
        """
        self.info = await self.client.get_info()

    async def _async_update_data(self) -> FireplaceStats:
        """Fetch data from API endpoint."""
        try:
            self.stats = await self.client.get_stats()

        except NeverdarkApiError as err:
            raise UpdateFailed("Unable to connect to the neverdark device") from err

        return self.stats
