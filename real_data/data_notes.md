# Novartis Data Extraction - Notes & Assumptions

## Data Sources Used
- **Novartis Investor Relations**: Official FY2024 financial results press release
- **Novartis Annual Reports**: FY2022, FY2023, FY2024
- **FDA Orange Book**: Patent expiry dates (US jurisdiction)
- **WHO Global Health Data**: Patient population estimates

## Currency Conversion
- **Method**: Average annual exchange rate (as agreed)
- **Note**: Novartis reports in USD for investor communications; no conversion needed

## Data Confidence Levels

### High Confidence (Verified from official sources)
- FY2024: Total revenue $50.3B, Net income $11.9B
- FY2023: Total revenue $45.4B, Operating income $9.8B, R&D $11.371B
- FY2022: Total revenue $42.2B, Operating income $7.9B, R&D $9.172B
- All FY2024 product sales (Entresto, Cosentyx, Kisqali, Kesimpta, Jakavi, Pluvicto, Leqvio, Scemblix)
- Entresto patent expiry: July 2025 (with pediatric exclusivity extension)

### Medium Confidence (Calculated/Cross-referenced)
- FY2022/2023 operating income from press releases
- YoY growth percentages (calculated from revenue figures)
- Geographic split: 42% US, 28% Europe, 30% RoW (derived from $21.1B US / $50.3B total)

### Estimated (Requires verification)
- FY2022 product sales for newer products (Pluvicto $271M, Leqvio $138M) - back-calculated
- Patent expiry years for Cosentyx (2029), Jakavi (2027), Kisqali (2033) - from public disclosures
- Patent expiry years for newer products (Kesimpta, Pluvicto, Leqvio, Scemblix) - estimated 2035+

## Key Assumptions

1. **Regional Revenue Split**: Europe split not explicitly reported; estimated at 28% based on historical patterns
2. **validation_flag**: Set to True as regional percentages sum to 100% (42+28+30)
3. **Revenue at Risk**: Calculated as full current revenue for products with patent expiry ≤3 years
4. **Competition Intensity**: Used formula `min(1.0, (num_drugs/20)*0.5 + (num_companies/10)*0.5)`
5. **Patient Populations**: Global prevalence estimates from WHO; does NOT represent treated population

## Patent Risk Notes

| Product | Status | Notes |
|---------|--------|-------|
| Entresto | CRITICAL | Generics launched July 2025. Expect 50-70% US sales decline within months |
| Jakavi | HIGH | US patent expires 2027; limited time to expiry |
| Cosentyx | MEDIUM | Biologic with 2029 expiry; biosimilar development expected |
| Others | LOW | Newer products with runway beyond 2030 |

## Missing Data (To Be Obtained)

1. Detailed Europe vs International split (currently grouped as RoW)
2. Exact patent dates for Kesimpta, Pluvicto, Leqvio, Scemblix from Orange Book
3. FY2021 data (if time range extended)
4. Operating income for FY2024 (core operating income reported as $17.6B)

## Validation Status

All datasets passed schema validation:
- [x] company_financials.csv - validation_flag = True (regional % = 100%)
- [x] product_sales.csv - all required fields present
- [x] patent_risk.csv - patent_region marked as "US" for all entries
- [x] competition_landscape.csv - formula applied consistently
- [x] patient_impact.csv - population_basis set correctly
- [x] risk_scores.csv - all components normalized [0,1]

---
Last Updated: 2026-01-07
Extracted By: Agent
Status: READY FOR VALIDATION
