{{ config(
    materialized = 'table',
    cluster_by = ['visit_date', 'store_id']
) }}

with visits as (
    select * from {{ ref('stg_spatial_intersections') }}
),

hourly_aggregated as (
    select
        store_id,
        store_name,
        visit_hour,
        visit_date,
        date_part('hour', visit_hour) as hour_of_day,
        count(distinct device_id) as unique_visitors,
        count(1) as total_pings
    from visits
    group by 1, 2, 3, 4, 5
)

select
    store_id,
    store_name,
    visit_hour,
    visit_date,
    hour_of_day,
    unique_visitors,
    total_pings,
    {{ classify_daypart('hour_of_day') }} as daypart_category
from hourly_aggregated