
{{ config(materialized='view') }}

select
    trim(country_code) as country_code,
    trim(country_name) as country_name,
    trim(indicator_code) as indicator_code,
    trim(indicator_name) as indicator_name,
    year,
    value,
    trim(unit) as unit,
    trim(obs_status) as obs_status,
    decimal
from {{ source('silver', 'silver_worldbank_indicators') }}
