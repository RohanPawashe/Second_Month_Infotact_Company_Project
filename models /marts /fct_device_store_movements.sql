{{ config(
    materialized = 'incremental',
    unique_key = 'movement_id',
    cluster_by = ['visit_date', 'device_id']
) }}

with intersections as (
    select
        device_id,
        store_id,
        store_name,
        ping_timestamp,
        visit_hour,
        visit_date
    from {{ ref('stg_spatial_intersections') }}

    {% if is_incremental() %}
        -- Only process new pings since the last dbt run
        where ping_timestamp > (select max(current_ping_timestamp) from {{ this }})
    {% endif %}
),

ordered_visits as (
    select
        device_id,
        store_id as current_store_id,
        store_name as current_store_name,
        ping_timestamp as current_ping_timestamp,
        visit_hour,
        visit_date,
        lag(store_id) over (
            partition by device_id, visit_date
            order by ping_timestamp
        ) as previous_store_id,
        lag(store_name) over (
            partition by device_id, visit_date
            order by ping_timestamp
        ) as previous_store_name,
        lag(ping_timestamp) over (
            partition by device_id, visit_date
            order by ping_timestamp
        ) as previous_ping_timestamp
    from intersections
)

select
    md5(
        concat(
            device_id, '-',
            coalesce(previous_store_id, 'ORIGIN'), '-',
            current_store_id, '-',
            cast(current_ping_timestamp as varchar)
        )
    ) as movement_id,
    device_id,
    visit_date,
    visit_hour,
    previous_store_id,
    previous_store_name,
    current_store_id,
    current_store_name,
    previous_ping_timestamp,
    current_ping_timestamp,
    datediff('minute', previous_ping_timestamp, current_ping_timestamp) as transition_minutes
from ordered_visits
where previous_store_id is not null
  and previous_store_id != current_store_id
