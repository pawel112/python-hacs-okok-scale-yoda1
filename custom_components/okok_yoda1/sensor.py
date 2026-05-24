"""Sensor platform dla OKOK Yoda1."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from . import DOMAIN, CONF_HEIGHT, CONF_WEIGHT_ENTITY

DEVICE_INFO = DeviceInfo(
    identifiers={(DOMAIN, "okok_yoda1_device")},
    name="OKOK Yoda1",
    manufacturer="OKOK",
    model="Yoda1",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    config = {**entry.data, **entry.options}
    weight_entity = config[CONF_WEIGHT_ENTITY]
    height = float(config[CONF_HEIGHT])

    entities = [
        Yoda1WeightSensor(hass, entry, weight_entity, height),
        Yoda1HeightSensor(hass, entry, height),
        Yoda1BMISensor(hass, entry, weight_entity, height),
    ]
    async_add_entities(entities, update_before_add=True)


class Yoda1WeightSensor(SensorEntity):
    """Waga pobierana z encji ESP32."""

    _attr_has_entity_name = True
    _attr_name = "Waga"
    _attr_native_unit_of_measurement = "kg"
    _attr_device_class = SensorDeviceClass.WEIGHT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:scale-bathroom"
    _attr_should_poll = False
    _attr_device_info = DEVICE_INFO

    def __init__(self, hass, entry, weight_entity, height):
        self.hass = hass
        self._source = weight_entity
        self._height = height
        self._attr_unique_id = f"{entry.entry_id}_weight"

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_track_state_change_event(
                self.hass, [self._source], self._handle_change
            )
        )
        self._refresh()

    @callback
    def _handle_change(self, event) -> None:
        self._refresh()
        self.async_write_ha_state()

    def _refresh(self) -> None:
        state = self.hass.states.get(self._source)
        if state is None or state.state in ("unknown", "unavailable", ""):
            self._attr_native_value = None
            return
        try:
            self._attr_native_value = round(float(state.state), 1)
        except (ValueError, TypeError):
            self._attr_native_value = None

    @property
    def available(self) -> bool:
        state = self.hass.states.get(self._source)
        return state is not None and state.state not in ("unknown", "unavailable")


class Yoda1HeightSensor(SensorEntity):
    """Wzrost — wartość ustawiona w konfiguracji."""

    _attr_has_entity_name = True
    _attr_name = "Wzrost"
    _attr_native_unit_of_measurement = "m"
    _attr_device_class = None
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:human-male-height"
    _attr_should_poll = False
    _attr_device_info = DEVICE_INFO

    def __init__(self, hass, entry, height):
        self.hass = hass
        self._height = height
        self._attr_unique_id = f"{entry.entry_id}_height"
        self._attr_native_value = round(height, 2)

    async def async_added_to_hass(self) -> None:
        pass

    @property
    def available(self) -> bool:
        return True


class Yoda1BMISensor(SensorEntity):
    """BMI wyliczane automatycznie z wagi i wzrostu."""

    _attr_has_entity_name = True
    _attr_name = "BMI"
    _attr_native_unit_of_measurement = "kg/m²"
    _attr_device_class = None
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:human"
    _attr_should_poll = False
    _attr_device_info = DEVICE_INFO

    def __init__(self, hass, entry, weight_entity, height):
        self.hass = hass
        self._source = weight_entity
        self._height = height
        self._attr_unique_id = f"{entry.entry_id}_bmi"

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_track_state_change_event(
                self.hass, [self._source], self._handle_change
            )
        )
        self._refresh()

    @callback
    def _handle_change(self, event) -> None:
        self._refresh()
        self.async_write_ha_state()

    def _refresh(self) -> None:
        state = self.hass.states.get(self._source)
        if state is None or state.state in ("unknown", "unavailable", ""):
            self._attr_native_value = None
            self._attr_extra_state_attributes = {}
            return
        try:
            weight = float(state.state)
            bmi = weight / (self._height ** 2)
            self._attr_native_value = round(bmi, 1)
            # Klasyfikacja WHO
            if bmi < 18.5:
                kategoria = "Niedowaga"
            elif bmi < 25.0:
                kategoria = "Prawidłowa waga"
            elif bmi < 30.0:
                kategoria = "Nadwaga"
            elif bmi < 35.0:
                kategoria = "Otyłość I stopnia"
            elif bmi < 40.0:
                kategoria = "Otyłość II stopnia"
            else:
                kategoria = "Otyłość III stopnia"
            self._attr_extra_state_attributes = {
                "kategoria": kategoria,
                "waga_kg": round(weight, 1),
                "wzrost_m": self._height,
            }
        except (ValueError, TypeError):
            self._attr_native_value = None
            self._attr_extra_state_attributes = {}

    @property
    def available(self) -> bool:
        state = self.hass.states.get(self._source)
        return state is not None and state.state not in ("unknown", "unavailable")
