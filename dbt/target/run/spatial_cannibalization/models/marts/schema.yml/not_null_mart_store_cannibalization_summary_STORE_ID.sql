
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select STORE_ID
from SPATIAL_ANALYTICS.CORE.mart_store_cannibalization_summary
where STORE_ID is null



  
  
      
    ) dbt_internal_test