with hourly as (
    select * from {{ ref('int_store_hourly_footfall') }}
)

select
    store_id,
    store_name,
    visit_date,
    sum(case when daypart_category = 'Morning Rush' then unique_visitors else 0 end) as morning_rush_visitors,
    sum(case when daypart_category = 'Lunch Peak' then unique_visitors else 0 end) as lunch_peak_visitors,
    sum(case when daypart_category = 'Evening Rush' then unique_visitors else 0 end) as evening_rush_visitors,
    sum(case when daypart_category = 'Off-Peak' then unique_visitors else 0 end) as off_peak_visitors,
    round(
        (morning_rush_visitors + evening_rush_visitors) / 
        nullif(off_peak_visitors, 0), 2
    ) as rush_to_offpeak_ratio
from hourly
group by 1, 2, 3
