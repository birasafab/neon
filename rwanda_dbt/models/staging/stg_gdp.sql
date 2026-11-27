select
    country_code,
    year,
    gdp_usd,
    loaded_at
from {{ source('raw', 'wb_gdp') }}
where gdp_usd is not null