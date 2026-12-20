
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select STORE_ID
from SPATIAL_ANALYTICS.CORE.fct_spatial_cannibalization
where STORE_ID is null



  
  
      
    ) dbt_internal_test