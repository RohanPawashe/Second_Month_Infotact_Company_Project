with source as (
    select * from {{ source('raw_stage', 'raw_gps_pings') }}
)

select
    cast(device_id as varchar(64)) as device_id,
    cast(latitude as float) as latitude,
    cast(longitude as float) as longitude,
    cast(accuracy_m as float) as accuracy_meters,
    cast(ping_timestamp as timestamp_ntz) as ping_timestamp,
    date_trunc('hour', ping_timestamp) as ping_hour,
    cast(ping_timestamp as date) as ping_date,
    geo_point
from source
where latitude between -90 and 90
  and longitude between -180 and 180
  and accuracy_m <= 30.0