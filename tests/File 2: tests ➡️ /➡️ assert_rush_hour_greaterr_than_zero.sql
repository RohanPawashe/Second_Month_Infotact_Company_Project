-- This test checks for data integrity: Rush hour footfall must not be 0
select
    store_id,
    visit_date,
    morning_rush_visitors,
    evening_rush_visitors
from {{ ref('int_commuter_peaks') }}
where morning_rush_visitors = 0 
   or evening_rush_visitors = 0
