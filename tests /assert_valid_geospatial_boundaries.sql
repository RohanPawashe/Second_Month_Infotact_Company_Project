-- Fails if any store movement arc has out-of-range coordinates or negative distance
select
    cannibalization_pair_id,
    origin_latitude,
    origin_longitude,
    destination_latitude,
    destination_longitude,
    store_distance_meters
from {{ ref('mart_commuter_movement_arcs') }}
where origin_latitude not between -90 and 90
   or origin_longitude not between -180 and 180
   or destination_latitude not between -90 and 90
   or destination_longitude not between -180 and 180
   or store_distance_meters < 0
