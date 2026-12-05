from schema_mapper import SchemaMappingAgent

# Define aliases for your own dataset/domain.
my_aliases = {
    "nitrogen": ["n", "soil_n", "nitrogen_content"],
    "phosphorus": ["p", "soil_p"],
    "potassium": ["k", "soil_k"],
    "ph": ["soil_ph", "ph_value"],
    "temperature": ["temp", "avg_temp"],
    "humidity": ["relative_humidity"],
    "rainfall": ["rain", "precipitation"],
    "crop": ["crop_name", "label"],
    "yield": ["crop_yield", "production"],
}

agent = SchemaMappingAgent(
    aliases=my_aliases,
    review_threshold=0.80,
)

columns = [
    "Soil_N",
    "P",
    "avg_temp",
    "rainfall_total",
    "Crop_Name",
    "soil_moisture",
]

for result in agent.map_schema(columns):
    print(result)
