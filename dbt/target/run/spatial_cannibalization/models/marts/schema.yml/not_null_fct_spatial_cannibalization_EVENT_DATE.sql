
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select EVENT_DATE
from SPATIAL_ANALYTICS.CORE.fct_spatial_cannibalization
where EVENT_DATE is null



  
  
      
    ) dbt_internal_test