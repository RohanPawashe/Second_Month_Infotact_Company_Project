
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select EVENT_DATE
from SPATIAL_ANALYTICS.CORE.mart_store_cannibalization_summary
where EVENT_DATE is null



  
  
      
    ) dbt_internal_test