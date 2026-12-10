
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select H3_INDEX_RES8
from SPATIAL_ANALYTICS.CORE.fct_spatial_cannibalization
where H3_INDEX_RES8 is null



  
  
      
    ) dbt_internal_test