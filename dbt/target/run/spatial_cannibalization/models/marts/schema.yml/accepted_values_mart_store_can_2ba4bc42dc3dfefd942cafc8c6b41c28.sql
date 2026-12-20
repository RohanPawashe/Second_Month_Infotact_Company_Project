
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        STORE_EXPOSURE_STATUS as value_field,
        count(*) as n_records

    from SPATIAL_ANALYTICS.CORE.mart_store_cannibalization_summary
    group by STORE_EXPOSURE_STATUS

)

select *
from all_values
where value_field not in (
    'CRITICAL_EXPOSURE','ELEVATED_EXPOSURE','NORMAL_EXPOSURE'
)



  
  
      
    ) dbt_internal_test