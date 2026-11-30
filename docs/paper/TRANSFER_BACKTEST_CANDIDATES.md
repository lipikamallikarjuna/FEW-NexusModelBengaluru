# Documented transfers for an external backtest (draft: to check)

The test: for each transfer from an origin city to a destination city, compute the context similarity between them with the model's transfer score, and check whether higher similarity goes with a better outcome at the destination. Each row needs a source for the destination outcome before it is used.

| Intervention | Origin (outcome) | Destination | Destination outcome (to verify) |
|---|---|---|---|
| Bus rapid transit | Curitiba, Brazil (worked) | Bogotá, Colombia (TransMilenio) | worked, with later overcrowding |
| Bus rapid transit | Bogotá | Delhi, India | failed: corridor dismantled 2016 |
| Bus rapid transit | Bogotá | Ahmedabad, India (Janmarg) | worked / mixed |
| Bus rapid transit | Bogotá | Jakarta, Indonesia (TransJakarta) | mixed, improving |
| Bus rapid transit | Bogotá | Pune, India | mixed |
| Congestion charging | Singapore (worked) | London, UK (2003) | worked |
| Congestion charging | London | Stockholm, Sweden (2006) | worked after a trial and referendum |
| Congestion charging | London | Edinburgh, UK (2005) | failed at referendum |
| Congestion charging | London, Stockholm | New York, USA (2025) | new; early results |
| Odd-even car rationing | Mexico City (Hoy No Circula, mixed) | Delhi, India | mixed / short-lived |
| Bike sharing | Paris, France (Vélib, worked) | many Indian cities | mixed; several schemes closed |
| Utility turnaround (non-revenue water) | Phnom Penh, Cambodia (worked) | other utilities | to find documented attempts |
| Waste segregation at source | Indore, India (worked) | other Indian cities | to find documented attempts |
| Animal birth control | Jaipur, India (worked) | other Indian cities | mixed |

Target: at least 30 origin-destination pairs with sourced destination outcomes. Add pairs from the OECD/Bloomberg city-learning survey cases where outcomes are reported.
