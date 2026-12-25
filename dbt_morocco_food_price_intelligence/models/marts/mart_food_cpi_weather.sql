
{{ config(materialized='table') }}

select
    city,
    category_code,
    category_name,
    month,

    -- Food price index
    cpi_index,

    -- Monthly weather indicators
    temp_mean,
    temp_max,
    temp_min,
    precipitation,
    observation_days,

    -- Weather availability indicator
    case
        when temp_mean is not null then true
        else false
    end as has_weather_data

from {{ ref('int_city_monthly_food_weather') }}
