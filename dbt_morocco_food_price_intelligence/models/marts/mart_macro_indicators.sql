{{ config(materialized='table') }}

select
    country_code,
    country_name,

    indicator_code,
    indicator_name,

    year,
    value,
    unit,

    obs_status,
    decimal

from {{ ref('stg_worldbank_indicators') }}