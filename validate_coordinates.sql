{% macro validate_coordinates(lat, lon) %}
    ({{ lat }} between -90.0 and 90.0) and ({{ lon }} between -180.0 and 180.0)
{% endmacro %}