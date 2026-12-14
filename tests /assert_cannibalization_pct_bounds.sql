-- Fails if overlap or cannibalization percentages fall outside 0% to 100%
select
    cannibalization_pair_id,
    overlap_pct,
    cannibalization_pct
from {{ ref('mart_store_cannibalization') }}
where overlap_pct < 0
   or overlap_pct > 100
   or cannibalization_pct < 0
   or cannibalization_pct > 100
