with source as (
    select * from {{ source('raw_stage', 'raw_stores') }}
)

select
    cast(store_id as varchar(32)) as store_id,
    trim(store_name) as store_name,
    cast(latitude as float) as latitude,
    cast(longitude as float) as longitude,
    store_geom
from source
where latitude is not null
  and longitude is not null