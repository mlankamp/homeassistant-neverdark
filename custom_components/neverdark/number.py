"""Number platform for Neverdark fireplaces."""

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NeverdarkConfigEntry
from .entity import NeverdarkDeviceEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NeverdarkConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Neverdark number entities based on a config entry."""
    coordinator = entry.runtime_data
    async_add_entities([NeverdarkLevelNumber(coordinator, coordinator.info.dev_id)])


class NeverdarkLevelNumber(NeverdarkDeviceEntity, NumberEntity):
    """Flame level slider for a Neverdark fireplace."""

    _attr_translation_key = "target_temperature"
    _attr_icon = "mdi:thermometer"
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = PERCENTAGE

    def __init__(self, coordinator, serial_number: str) -> None:
        """Initialize the flame level number entity."""
        super().__init__(
            coordinator,
            EntityDescription(key="target_temperature"),
            serial_number,
        )

    @property
    def native_value(self) -> int | None:
        """Return the current flame level."""
        if self.stats is None:
            return None
        return self.stats.target_temperature

    @property
    def available(self) -> bool:
        """Return if the entity is available."""
        return super().available and self.stats is not None

    async def async_set_native_value(self, value: float) -> None:
        """Set the flame level on the device."""
        await self.coordinator.client.set_level(int(value))
        await self.coordinator.async_request_refresh()
