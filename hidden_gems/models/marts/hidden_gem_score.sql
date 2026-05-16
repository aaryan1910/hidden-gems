WITH census AS (
    SELECT * FROM {{ ref('stg_city_census') }}
),

prices AS (
    SELECT * FROM {{ ref('stg_city_prices') }}
),

joined AS (
    SELECT
        c.city_name,
        c.state,
        c.population,
        c.median_household_income,
        c.median_gross_rent,
        c.median_home_value,
        c.unemployment_rate,
        p.all_items_rpp,
        p.goods_rpp,
        p.other_services_rpp
    FROM census c
    LEFT JOIN prices p
    ON LOWER(c.city_name) = LOWER(p.city_name)
    AND c.state = p.state
),

scored AS (
    SELECT
        city_name,
        state,
        population,
        median_household_income,
        median_gross_rent,
        median_home_value,
        unemployment_rate,
        all_items_rpp,
        goods_rpp,
        other_services_rpp,

        -- Rent to income ratio (lower is better)
        ROUND(median_gross_rent * 12 / NULLIF(median_household_income, 0) * 100, 2) AS rent_to_income_pct,

        -- Affordability score (higher = more affordable)
        ROUND(100 - (median_gross_rent * 12 / NULLIF(median_household_income, 0) * 100), 2) AS affordability_score,

        -- Opportunity score (higher = more opportunity)
        ROUND(100 - unemployment_rate, 2) AS opportunity_score,

        -- COL score (higher = cheaper than national average)
        ROUND(200 - COALESCE(all_items_rpp, 100), 2) AS col_score

    FROM joined
),

final AS (
    SELECT
        *,
        -- Hidden Gem Score: weighted combination
        ROUND(
            (affordability_score * 0.4) +
            (opportunity_score * 0.3) +
            (col_score * 0.3)
        , 2) AS hidden_gem_score
    FROM scored
)

SELECT * FROM final
WHERE all_items_rpp IS NOT NULL
ORDER BY hidden_gem_score DESC