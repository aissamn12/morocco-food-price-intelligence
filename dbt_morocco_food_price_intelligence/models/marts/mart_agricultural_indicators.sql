{{ config(materialized='table') }}

select
    area_code,
    area_code_m49,
    area,

    item_code,
    item,
    item_code_cpc,

    element_code,
    element,

    year_code,
    year,

    value,
    unit,
    flag,
    note

from {{ ref('stg_faostat_agricultural_production') }}