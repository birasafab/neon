select
    country_code,
    year,
    value as population,
    loaded_at
from {{ source('raw', 'wb_population') }}
where value is not null