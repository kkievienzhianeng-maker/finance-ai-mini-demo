# SEC and HKEX only

External financial evidence is restricted to HTTPS resources on these official hosts:

- `www.hkexnews.hk`, `www1.hkexnews.hk`, `www.hkex.com.hk`.
- `www.sec.gov`, `sec.gov`, `data.sec.gov`.

The collector validates both the initial URL and every redirect. Issuer websites, SFC, commercial data providers and arbitrary hosts are rejected. A confirmed borrower rating evidence URL must also follow this rule. Technical software/community links are not financial data sources.

## Comparison scope

The public seed includes HKEX financial/bond disclosures and SEC US GAAP facts for Duke Energy Corporation. Financial currency, period, metric definition and legal entity remain explicit. A cross-country context comparison does not qualify as a same-currency, rating-matched bond-pricing comparison. The program does not pool US and Hong Kong risk into an asserted market quote.

Three historic bonds previously sourced only from issuer press releases were removed from the active catalog. Their old runs and files are preserved separately outside the active package. The remaining four bond records are supported by HKEX disclosures.

## Access and failure behavior

A direct SEC prospectus download returned HTTP 403. It was not bypassed and no successful download was claimed. A single-company request to the SEC's official Company Facts API succeeded. The active SEC seed facts are supported by that downloaded JSON, not the blocked prospectus.

The retrieval record distinguishes API/PDF success, original snapshot matches, changed snapshots and failures. Exit code 2 means at least one source retrieval/extraction failed; exit code 3 means a downloaded source changed relative to the reviewed snapshot. Do not silently approve a changed snapshot. Use the reviewed offline seed if clearly labelled, or obtain and review a new allowed-source snapshot.
