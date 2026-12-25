
{{ config(materialized='view') }}

with food_cpi as (

    select
        city,
        category_code,
        category_name,
        month,
        cpi_index
    from {{ ref('stg_hcp_food_cpi') }}

),

weather as (

    select
        city,
        month,
        temp_mean,
        temp_max,
        temp_min,
        precipitation,
        observation_days
    from {{ ref('stg_weather_monthly') }}

),

joined as (

    select
        cpi.city,
        cpi.category_code,
        cpi.category_name,
        cpi.month,
        cpi.cpi_index,

        weather.temp_mean,
        weather.temp_max,
        weather.temp_min,
        weather.precipitation,
        weather.observation_days

    from food_cpi as cpi

    left join weather
        on cpi.city = weather.city
        and cpi.month = weather.month

)

select * from joined
