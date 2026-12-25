
{{ config(materialized='view') }}

select
    area_code,
    area_code_m49,
    trim(area) as area,
    item_code,
    item_code_cpc,
    trim(item) as item,
    element_code,
    trim(element) as element,
    year_code,
    year,
    trim(unit) as unit,
    value,
    trim(flag) as flag,
    trim(note) as note
from {{ source('silver', 'silver_morocco_agricultural_production') }}
