WITH source AS (
    SELECT * FROM {{ source('raw', 'city_price_parity') }}
),

cleaned AS (
    SELECT
        -- Extract city name: take everything before the first comma
        TRIM(SPLIT_PART(SPLIT_PART(city_name, ' (Metropolitan Statistical Area)', 1), ',', 1)) AS city_name,
        
        -- Extract state: take what's after the comma, before the MSA suffix
        TRIM(SPLIT_PART(SPLIT_PART(city_name, ' (Metropolitan Statistical Area)', 1), ', ', 2)) AS state,
        
        geo_fips,
        all_items_rpp,
        goods_rpp,
        other_services_rpp,
        year
    FROM source
)

SELECT * FROM cleaned