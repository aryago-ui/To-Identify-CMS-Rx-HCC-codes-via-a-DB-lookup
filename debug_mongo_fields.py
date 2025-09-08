from pymongo import MongoClient
import json
from bson import ObjectId  # 👈 Needed to check and convert ObjectId

# === Normalize MongoDB keys (remove newlines, extra spaces) ===
def normalize_key(key: str) -> str:
    return key.replace('\n', ' ').strip()

# === Custom JSON serializer to handle ObjectId and other types ===
def json_converter(o):
    if isinstance(o, ObjectId):
        return str(o)
    return str(o)  # Optional: fallback to string for any unknown types

# === Fetch all records from MongoDB ===
def fetch_all_icd_records():
    print("📦 Connecting to MongoDB...")
    client = MongoClient("mongodb://192.168.35.50:27017/")  # Change if needed
    db = client["code-ez-ide-nitish"]
    collection = db["excel_records"]

    print("⬇️ Fetching records from MongoDB...")
    all_records = []

    for record in collection.find({}):
        cleaned_record = {}
        for key, value in record.items():
            normalized_key = normalize_key(key)
            cleaned_record[normalized_key] = value
        all_records.append(cleaned_record)

    print(f"✅ Fetched {len(all_records)} records.")
    return all_records

# === Save the records to a JSON file ===
def save_to_json(data, filename="raw_icd_data.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False, default=json_converter)
    print(f"📁 Saved all records to: {filename}")

# === Main Execution ===
if __name__ == "__main__":
    records = fetch_all_icd_records()
    save_to_json(records)
