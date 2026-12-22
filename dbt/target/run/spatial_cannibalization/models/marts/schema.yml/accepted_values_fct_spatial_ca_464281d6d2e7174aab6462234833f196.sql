
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

with all_values as (

    select
        PEER_RELATIONSHIP as value_field,
        count(*) as n_records

    from SPATIAL_ANALYTICS.CORE.fct_spatial_cannibalization
    group by PEER_RELATIONSHIP

)

select *
from all_values
where value_field not in (
    'SISTER_STORE','COMPETITOR_STORE'
)



  
  
      
    ) dbt_internal_test