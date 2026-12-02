# RaftarExpress 60-Day Synthetic Data Assumptions (Lahore)
- **Privacy**: 100% synthetic coordinates & order records generated from OpenStreetMap area centroids; zero real customer PII.
- **Volume & Fleet**: 800 motorbike riders (25 kg capacity each) across 6 Lahore hubs (Gulberg, Model Town, DHA, Johar Town, Mall Road, Bahria Town); 12,000 representative orders sampled over 60 days (matching 25k/day temporal/spatial distributions).
- **Peaks & Calendar**: Lunch (12–14h) and Dinner (19–22h) peaks; Ramadan (days 15–44) shifts volume to Iftar (17–19h) & Sehri (3–4h); Sale days (6 days) increase order volume & prep times.
- **Weather & Traffic**: 7 Monsoon rain days apply a 0.68x speed multiplier on road travel times; rush hours apply 0.72x.
- **COD Refusal**: 74% COD share; refusal probability driven by prior customer refusal count, unconfirmed phone status, high ticket (> PKR 4,500), late delivery, and post-22h delivery.