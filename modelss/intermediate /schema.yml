with source as (
    select * from {{ source('raw_stage', 'raw_spatial_intersections') }}
)

select
    cast(device_id as varchar(64)) as device_id,
    cast(store_id as varchar(32)) as store_id,
    cast(store_name as varchar(128)) as store_name,
    cast(ping_timestamp as timestamp_ntz) as ping_timestamp,
    date_trunc('hour', ping_timestamp) as visit_hour,
    cast(ping_timestamp as date) as visit_date
from source
