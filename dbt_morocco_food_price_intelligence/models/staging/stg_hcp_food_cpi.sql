
{{ config(materialized='view') }}

select
    trim(city) as city,
    trim(category_code) as category_code,
    trim(category_name) as category_name,
    month,
    cpi_index
from {{ source('silver', 'silver_hcp_food_cpi') }}
