# 1. Use case and how to score a "beach day"

## The user and the job
**Who it's for:** South Florida locals and visitors deciding *"Should I go to the beach today, or which day this week, and which beach?"*
**What they want to see fast:** one verdict per day (**Great / Good / Fair / Poor**), the reason in a few words ("windy, rough surf"), and the details (rain chance, UV, wind, waves, water temperature, sunset) one tap away.

**Core flows**
1. **Open the app:** the last-used beach shows today's verdict and the next 4–6 days.
2. **Change beach:** pick from a short list of South Florida beaches (below). Optionally pick the nearest one using location (this needs `geolocation=(self)` in `Permissions-Policy`; the template currently blocks it).
3. **Pick a day:** see an hourly strip for 8am–7pm with the best window highlighted ("Best: 9–11am").
4. **Offline:** show the last forecast, clearly labelled with when it was fetched.

## Beaches for v1
Coordinates are **approximate (verify on a map before shipping)**. The marine model works on a grid of roughly 5–25 km, so a point slightly offshore gives better wave data than one on the sand.

| Beach | Lat | Lon |
|---|---|---|
| Jupiter Beach | 26.94 | -80.07 |
| Palm Beach (Midtown) | 26.70 | -80.03 |
| Delray Beach | 26.46 | -80.06 |
| Boca Raton (South Beach Park) | 26.36 | -80.07 |
| Fort Lauderdale Beach | 26.12 | -80.10 |
| Hollywood Beach | 26.01 | -80.12 |
| Miami Beach (South Beach) | 25.78 | -80.13 |
| Key Biscayne (Crandon Park) | 25.71 | -80.15 |
| Key West (Smathers Beach) | 24.55 | -81.77 |

Keep the list in a single `site/beaches.json` file, so agents can add a beach without touching any code.

## Data sources

### Open-Meteo Forecast API (verify variable names on https://open-meteo.com/en/docs)
- **Endpoint:** `https://api.open-meteo.com/v1/forecast`, with `latitude`, `longitude`, `timezone=America/New_York`, `forecast_days` (1–16; default 7) and the units `temperature_unit=fahrenheit`, `wind_speed_unit=mph`, `precipitation_unit=inch`.
- **Hourly (verify):** `temperature_2m`, `apparent_temperature`, `precipitation_probability`, `precipitation`, `weather_code`, `cloud_cover`, `wind_speed_10m`, `wind_gusts_10m`, `wind_direction_10m`, `uv_index`, `is_day`.
- **Daily (verify):** `weather_code`, `temperature_2m_max`, `apparent_temperature_max`, `precipitation_probability_max`, `precipitation_sum`, `uv_index_max`, `wind_speed_10m_max`, `wind_gusts_10m_max`, `sunrise`, `sunset`, `sunshine_duration`.
- **Weather codes** follow the WMO standard: 0 clear; 1–3 mainly clear to overcast; 45/48 fog; 51–67 drizzle and rain; 80–82 showers; 95–99 thunderstorm. **(verify the table)**
- **License (from the official page):** *"Only for non-commercial use and less than 10.000 daily API calls"*; see https://open-meteo.com/en/terms. A commercial launch needs a paid plan. Cache responses (below) to stay far under the limit.

### Open-Meteo Marine API (official page: https://open-meteo.com/en/docs/marine-weather-api)
- **Endpoint:** `https://marine-api.open-meteo.com/v1/marine`, with the same `latitude`, `longitude`, `timezone` and `forecast_days`.
- **Hourly:** `wave_height`, `wave_direction`, `wave_period`, `wind_wave_height`, `swell_wave_height`, `swell_wave_period`, `swell_wave_direction`, `sea_surface_temperature` (°C), `sea_level_height_msl` (tides). Wave heights are in metres; wave directions are where the waves come **from**.
- **Daily:** `wave_height_max`, `wind_wave_height_max`, `swell_wave_height_max`, `swell_wave_period_max`.
- **The official limitation to show in the app:** *"Accuracy at coastal areas is limited. This is not suitable for coastal navigation."* The tide height is "completely unreliable further inland." So **never present the waves as a rip-current or safety rating.**

### Safety sources the score must not replace
- **Rip currents:** the NWS issues Surf Zone Forecasts with **Low / Moderate / High** rip-current risk (https://www.weather.gov/safety/ripcurrent-forecasts). A High risk means "life-threatening rip currents are likely". Open-Meteo doesn't provide this, so **link to the NWS Miami and Key West surf-zone forecasts** and show *"Check the beach flags and lifeguards."*
- **UV:** the EPA UV Index scale (https://www.epa.gov/sunsafety/uv-index-scale-0): 1–2 Low; 3–7 Moderate to High ("protection needed"); 8+ Very High to Extreme ("extra protection needed").

## Scoring model (v1, transparent and tunable)
The score covers **beach hours (8am–7pm local)**. For each hour, compute a score from 0 to 100. The day's score is the **best 3-hour window**, because people go for a few hours, not all day. Show the window.

Start each hour at 100 and subtract the penalties below. Every threshold lives in a single `site/scoring.json` file, so it can be tuned without code changes.

| Factor | Field | Penalty (start values, tune with users) |
|---|---|---|
| Rain chance | `precipitation_probability` | 0–20%: 0 · 21–40%: −10 · 41–60%: −25 · >60%: −45 |
| Thunderstorm | `weather_code` 95–99 | −60 **and cap the hour at 30** (lightning is a safety issue) |
| Rain falling | `precipitation` | >0.02 in: −15 |
| Wind | `wind_speed_10m` (mph) | ≤12: 0 · 13–18: −10 · 19–25: −25 · >25: −45 |
| Gusts | `wind_gusts_10m` | >30 mph: −10 extra |
| Feels-like temperature | `apparent_temperature` (°F) | 78–92: 0 · 72–77 or 93–98: −10 · 65–71 or 99–104: −25 · otherwise −40 |
| Clouds | `cloud_cover` | >80%: −10 (a cloudy beach is still OK) |
| Waves | `wave_height` (m→ft) | <2 ft: 0 · 2–4 ft: −10 · 4–6 ft: −25 · >6 ft: −40 |
| Water temperature | `sea_surface_temperature` (°F) | ≥78: 0 · 74–77: −5 · 70–73: −15 · <70: −25 |
| UV | `uv_index` | **No penalty.** High UV means a sunny day; show a sunscreen tip at UV 3–7 and a strong warning at 8+ (EPA). |

**Verdict:** 80+ **Great** · 65–79 **Good** · 45–64 **Fair** · under 45 **Poor**.
**Explain it:** list the two biggest penalties as plain words ("breezy, choppy water").
**Profiles (later):** *Swimmer* (waves and water temperature weigh more), *Sunbather* (rain and clouds weigh more), *Surfer* (bigger swell is a plus).

**Why this design:** every factor comes from a public, documented field. The rules are simple enough to unit-test with fixed sample data. And the safety-critical items (rip currents, lightning) are either capped or sent to official sources, never smoothed into a number.

## Caching and limits
- **Fetch once per beach per 30 minutes.** The service worker uses stale-while-revalidate (see doc 3). Forecast models update hourly to every 6 hours, and the marine models every 6–12 hours (Open-Meteo's model-updates page), so refetching more often adds nothing.
- **Request both APIs in parallel** and score in the browser. Two calls per beach view stays well within the 10,000 calls a day limit.

## Sources
- Open-Meteo Marine API: https://open-meteo.com/en/docs/marine-weather-api (variables, the limitation quote)
- Open-Meteo Forecast API: https://open-meteo.com/en/docs (license quote; variable names **verify**)
- Open-Meteo terms: https://open-meteo.com/en/terms
- Open-Meteo model updates: https://open-meteo.com/en/docs/model-updates
- EPA UV Index scale: https://www.epa.gov/sunsafety/uv-index-scale-0
- NWS rip current forecasts: https://www.weather.gov/safety/ripcurrent-forecasts
