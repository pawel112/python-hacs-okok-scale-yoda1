# OKOK Yoda1 — Home Assistant Integration

Integracja tworzy urządzenie **OKOK Yoda1** z encjami wagi, wzrostu i automatycznie wyliczanego BMI.

## Funkcje

- **Waga** — pobierana z dowolnej encji (np. ESP32)
- **Wzrost** — ustawiany ręcznie podczas konfiguracji (można zmienić w opcjach)
- **BMI** — wyliczane automatycznie

## Instalacja przez HACS

1. HACS → **Integracje** → ⋮ → **Repozytoria niestandardowe**
2. Wklej URL repozytorium, kategoria: **Integration**
3. Pobierz → zrestartuj HA
4. **Ustawienia → Urządzenia i usługi → Dodaj integrację** → "OKOK Yoda1"
5. Wpisz encję wagi i wzrost w metrach

## Zmiana wzrostu po instalacji

**Ustawienia → Urządzenia i usługi → OKOK Yoda1 → Konfiguruj**

## Encje

| Encja | Opis | Jednostka |
|-------|------|-----------|
| `sensor.waga` | Waga z ESP32 | kg |
| `sensor.wzrost` | Wzrost (z konfiguracji) | m |
| `sensor.bmi` | BMI | kg/m² |
