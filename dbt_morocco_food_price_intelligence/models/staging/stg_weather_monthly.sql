
{{ config(materialized='view') }}

select
    trim(city) as city,
    month,
    temp_mean,
    temp_max,
    temp_min,
    precipitation,
    observation_days
from {{ source('silver', 'silver_weather_monthly') }}
