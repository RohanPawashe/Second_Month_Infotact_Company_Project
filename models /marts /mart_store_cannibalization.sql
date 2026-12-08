{{ config(
    materialized = 'incremental',
    unique_key = 'cannibalization_pair_id',
    cluster_by = ['visit_date', 'source_store_id']
) }}

with daily_visits as (
    select distinct
        visit_date,
        store_id,
        store_name,
        device_id
    from {{ ref('stg_spatial_intersections') }}

    {% if is_incremental() %}
        where visit_date >= (select coalesce(max(visit_date), '1900-01-01') from {{ this }})
    {% endif %}
),

store_totals as (
    select
        visit_date,
        store_id,
        store_name,
        count(distinct device_id) as total_unique_visitors
    from daily_visits
    group by 1, 2, 3
),

store_overlap as (
    select
        a.visit_date,
        a.store_id as source_store_id,
        a.store_name as source_store_name,
        b.store_id as target_store_id,
        b.store_name as target_store_name,
        count(distinct a.device_id) as overlapping_visitors
    from daily_visits a
    inner join daily_visits b
        on a.device_id = b.device_id
       and a.visit_date = b.visit_date
       and a.store_id != b.store_id
    group by 1, 2, 3, 4, 5
),

directional_flow as (
    select
        visit_date,
        previous_store_id as source_store_id,
        current_store_id as target_store_id,
        count(distinct device_id) as cannibalized_commuters,
        round(avg(transition_minutes), 1) as avg_transition_minutes
    from {{ ref('fct_device_store_movements') }}

    {% if is_incremental() %}
        where visit_date >= (select coalesce(max(visit_date), '1900-01-01') from {{ this }})
    {% endif %}
    group by 1, 2, 3
)

select
    md5(concat(o.visit_date, '-', o.source_store_id, '-', o.target_store_id)) as cannibalization_pair_id,
    o.visit_date,
    o.source_store_id,
    o.source_store_name,
    o.target_store_id,
    o.target_store_name,
    st_src.total_unique_visitors as source_store_visitors,
    st_tgt.total_unique_visitors as target_store_visitors,
    o.overlapping_visitors,
    coalesce(df.cannibalized_commuters, 0) as cannibalized_commuters,
    coalesce(df.avg_transition_minutes, 0) as avg_transition_minutes,
    round((o.overlapping_visitors * 100.0) / nullif(st_src.total_unique_visitors, 0), 2) as overlap_pct,
    round((coalesce(df.cannibalized_commuters, 0) * 100.0) / nullif(st_src.total_unique_visitors, 0), 2) as cannibalization_pct,
    case
        when round((coalesce(df.cannibalized_commuters, 0) * 100.0) / nullif(st_src.total_unique_visitors, 0), 2) >= 25.0 then 'High Risk'
        when round((coalesce(df.cannibalized_commuters, 0) * 100.0) / nullif(st_src.total_unique_visitors, 0), 2) >= 10.0 then 'Moderate Risk'
        else 'Low Risk'
    end as cannibalization_risk_level
from store_overlap o
inner join store_totals st_src
    on o.visit_date = st_src.visit_date
   and o.source_store_id = st_src.store_id
inner join store_totals st_tgt
    on o.visit_date = st_tgt.visit_date
   and o.target_store_id = st_tgt.store_id
left join directional_flow df
    on o.visit_date = df.visit_date
   and o.source_store_id = df.source_store_id
   and o.target_store_id = df.target_store_id
