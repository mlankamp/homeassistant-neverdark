"""Support for Nederlandse Spoorwegen public transport."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from aioneverdark import FireplaceInfo, FireplaceStats
from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NeverdarkConfigEntry
from .entity import NeverdarkDeviceEntity


@dataclass(frozen=True, kw_only=True)
class NeverdarkSensorEntityDescription(SensorEntityDescription):
    """Describes Arve device entity."""

    info_fn: Callable[[FireplaceInfo], float | int | str] = lambda _: {}
    stats_fn: Callable[[FireplaceStats], float | int | str] = lambda _: {}


INFOSENSORS: tuple[NeverdarkSensorEntityDescription, ...] = (
    NeverdarkSensorEntityDescription(
        key="home_wifi",
        translation_key="home_wifi",
        info_fn=lambda data: data.home_wifi,
        icon="mdi:wifi",
    ),
    NeverdarkSensorEntityDescription(
        key="dev_mac",
        translation_key="dev_mac",
        info_fn=lambda data: data.dev_mac,
    ),
)

STATESENSORS: tuple[NeverdarkSensorEntityDescription, ...] = (
    NeverdarkSensorEntityDescription(
        key="fuel",
        translation_key="fuel",
        stats_fn=lambda stats: stats.fuel,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        icon="mdi:fuel",
    ),
    NeverdarkSensorEntityDescription(
        key="target_temperature",
        translation_key="target_temperature",
        stats_fn=lambda stats: stats.target_temperature,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        icon="mdi:thermometer",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NeverdarkConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Neverdark device based on a config entry."""
    coordinator = entry.runtime_data

    entities: list[Any] = [
        NeverdarkInfoSensor(coordinator, description, coordinator.info.dev_id)
        for description in INFOSENSORS
    ]

    entities.extend(
        NeverdarkStateSensor(coordinator, description, coordinator.info.dev_id)
        for description in STATESENSORS
    )

    async_add_entities(entities)


class NeverdarkInfoSensor(NeverdarkDeviceEntity, SensorEntity):
    """Define an Neverdark sensor."""

    entity_description: NeverdarkSensorEntityDescription

    @property
    def native_value(self) -> int | float | str:
        """State of the sensor."""
        return self.entity_description.info_fn(self.device)


class NeverdarkStateSensor(NeverdarkDeviceEntity, SensorEntity):
    """Define an Neverdark sensor."""

    entity_description: NeverdarkSensorEntityDescription

    @property
    def native_value(self) -> int | float | str:
        """State of the sensor."""
        return self.entity_description.stats_fn(self.stats)

    @property
    def available(self) -> bool:
        """Return if the sensor is available."""
        return super().available and self.stats is not None

    @property
    def unique_id(self) -> str:
        """Return a unique ID."""
        return f"{super()._attr_unique_id}_{self.entity_description.key}"
