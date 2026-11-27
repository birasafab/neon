{{ config(materialized='table', schema='marts') }}

select
    p.country_code,
    p.year,
    p.population,
    g.gdp_usd,
    round(g.gdp_usd / p.population, 2) as gdp_per_capita_usd
from {{ ref('stg_population') }} as p
inner join {{ ref('stg_gdp') }} as g
    on p.country_code = g.country_code
   and p.year = g.year