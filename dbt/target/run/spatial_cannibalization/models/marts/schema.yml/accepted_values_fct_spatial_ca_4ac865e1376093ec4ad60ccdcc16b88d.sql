
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        CANNIBALIZATION_SEVERITY_TIER as value_field,
        count(*) as n_records

    from SPATIAL_ANALYTICS.CORE.fct_spatial_cannibalization
    group by CANNIBALIZATION_SEVERITY_TIER

)

select *
from all_values
where value_field not in (
    'HIGH_SISTER_CANNIBALIZATION','MODERATE_SISTER_CANNIBALIZATION','HIGH_COMPETITOR_PRESSURE','MODERATE_COMPETITOR_PRESSURE','LOW_OVERLAP'
)



  
  
      
    ) dbt_internal_test