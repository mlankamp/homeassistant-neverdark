"""Arve base entity."""

from aioneverdark import FireplaceInfo, FireplaceStats
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import NeverdarkCoordinator


class NeverdarkDeviceEntity(CoordinatorEntity[NeverdarkCoordinator]):
    """Defines a base Neverdark device entity."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: NeverdarkCoordinator,
        description: EntityDescription,
        serial_number: str,
    ) -> None:
        """Initialize the Neverdark device entity."""
        super().__init__(coordinator)

        self.device_serial_number = serial_number

        self.entity_description = description

        self._attr_unique_id = f"{serial_number}_{description.key}"

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, serial_number)},
            manufacturer="Neverdark",
            model=self.device.model,
            serial_number=serial_number,
            sw_version=self.device.fw_ver,
            hw_version=self.device.hw_ver,
            name=self.device.model,
        )

    @property
    def device(self) -> FireplaceInfo:
        """Returns device instance info."""
        return self.coordinator.info

    @property
    def stats(self) -> FireplaceStats:
        """Returns device instance stats."""
        return self.coordinator.stats
