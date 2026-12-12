# SEC / HKEX source review

Reviewed on 11 December 2026. Only SEC and HKEX supply external comparison data. Source URLs and actual snapshot hashes are in data/public_peers.json. Original documents are not redistributed in this code package.

| Source | Platform | Evidence location | Qualification |
|---|---|---|---|
| hke_2026 | HKEX | Physical PDF pages 99, 285-287 | Historical USD series and January 2026 HKD issue. The HKD bond has an issuer call; series coupons are not current yields. |
| hke_2025 | HKEX | Physical PDF pages 6, 13 | HKEI half-year EBITDA/group net debt and separate HK Electric rating. Trust group, operating company and financing SPV are distinct. |
| clp_2025 | HKEX | Physical PDF pages 3, 8, 15 | Group EBITDAF/FFO cover and separate entity ratings. HKEX release is 8 August 2025, distinct from the issuer site's planned 11 August availability. |
| clp_2026 | HKEX | Physical PDF pages 8, 15 | Half-year group EBITDAF and month-only S&P affirmations. Not standalone covenant EBITDA. |
| Towngas_2022 | HKEX | Physical PDF pages 149-151, 153 | SLB amount, base coupon, price, dates and expected issue ratings. Coupon adjustment prevents plain fixed-coupon pooling. |
| Towngas_2025 | HKEX | Physical PDF pages 11-12 | Borrowings, deposits and quoted ratings. Deposits include restricted cash; missing like-for-like EBITDA remains unknown. |
| duke_sec_facts | SEC | Company Facts JSON, facts.us-gaap, USD units, accession 0001326160-26-000014, filed 26 February 2026 | FY2025 operating income/interest expense and year-end cash. USD values divided by 1,000,000. US GAAP accounting facts are not covenant EBITDA/cash-interest definitions. |

The SEC API snapshot was captured on 11 December 2026. Selected facts retain original reporting periods, filing dates and accessions; no future filing was selected. The snapshot is not assumed to be a complete live feed.

A direct SEC prospectus download failed with HTTP 403. It was not bypassed or labelled successful. The active SEC facts use a successfully downloaded official Company Facts JSON response instead.

Three bonds supported only by issuer press releases were removed. The active seed has six entity profiles, four groups and four HKEX bond records. US and Hong Kong metrics have different currency, period and accounting scope; they remain contextual comparisons, not a pooled market pricing sample.

No qualified current yield observations are present. The seed pricing result remains insufficient_evidence. Source review and independent arithmetic are separate checks. Hashes demonstrate local snapshot integrity only.
