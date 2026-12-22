{% macro classify_daypart(hour_column) %}
    case
        when {{ hour_column }} between 7 and 9 then 'Morning Rush'
        when {{ hour_column }} between 12 and 14 then 'Lunch Peak'
        when {{ hour_column }} between 17 and 19 then 'Evening Rush'
        else 'Off-Peak'
    end
{% endmacro %}