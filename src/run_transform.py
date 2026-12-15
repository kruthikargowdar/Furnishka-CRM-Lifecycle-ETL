from src.extract import extract_data
from src.transform import transform_data

# Extract raw CSV files
raw_data = extract_data()

# Transform and clean data
clean_data, id_map, rejects = transform_data(raw_data)

print("\nTRANSFORMATION SUMMARY")
print("----------------------")

for table, df in clean_data.items():
    print(f"{table}: {len(df)} rows")

print("\nDuplicate leads merged:", len(id_map))
print("Rejected records:", len(rejects))

print("\nID Mapping:")
print(id_map)

# Save reject records
rejects.to_csv(
    "output/rejects/rejected_records.csv",
    index=False
)

print("\nTransformation completed!")