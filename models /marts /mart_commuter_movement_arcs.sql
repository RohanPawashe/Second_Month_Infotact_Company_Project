{{ config(
    materialized = 'table',
    cluster_by = ['visit_date', 'cannibalization_risk_level']
) }}

with cannibalization as (
    select * from {{ ref('mart_store_cannibalization') }}
),

stores as (
    select
        store_id,
        store_name,
        latitude,
        longitude,
        store_geom
    from {{ ref('stg_stores') }}
)

select
    c.cannibalization_pair_id,
    c.visit_date,
    c.source_store_id,
    c.source_store_name,
    src.latitude as origin_latitude,
    src.longitude as origin_longitude,
    c.target_store_id,
    c.target_store_name,
    tgt.latitude as destination_latitude,
    tgt.longitude as destination_longitude,
    round(st_distance(src.store_geom, tgt.store_geom), 2) as store_distance_meters,
    c.source_store_visitors,
    c.target_store_visitors,
    c.overlapping_visitors,
    c.cannibalized_commuters,
    c.avg_transition_minutes,
    c.overlap_pct,
    c.cannibalization_pct,
    c.cannibalization_risk_level
from cannibalization c
inner join stores src
    on c.source_store_id = src.store_id
inner join stores tgt
    on c.target_store_id = tgt.store_id
where c.overlapping_visitors > 0
