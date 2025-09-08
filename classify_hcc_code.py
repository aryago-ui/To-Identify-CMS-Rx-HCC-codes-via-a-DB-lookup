from pymongo import MongoClient
from typing import Dict, Any, List
import math
import json

# === Normalize keys for flexible field matching ===
def normalize_key(key: str) -> str:
    return key.replace("\n", " ").strip()

# === Safely extract field from a MongoDB document ===
def get_value(record: Dict[str, Any], target_key: str) -> Any:
    for key in record:
        if normalize_key(key) == target_key:
            return record[key]
    return None

# === Valid number check (exclude NaN) ===
def valid_number(val: Any) -> bool:
    return val is not None and not (isinstance(val, float) and math.isnan(val))

# === Load ALL ICD data once from MongoDB ===
def load_icd_data() -> List[Dict[str, Any]]:
    print("⏳ Loading ICD records from MongoDB...")

    client = MongoClient("mongodb://192.168.35.50:27017/")
    db = client["code-ez-ide-nitish"]
    collection = db["excel_records"]

    cms_hcc_field = normalize_key("CMS-HCC Model Category V28")
    rx_hcc_field = normalize_key("RxHCC Model Category V08")

    icd_records: List[Dict[str, Any]] = []

    for record in collection.find({}):
        raw_code = get_value(record, "Diagnosis Code") or get_value(record, "Diagnosis\nCode")
        if not raw_code:
            continue

        icd_code = str(raw_code).strip().upper()
        if not icd_code:
            continue

        cms_hcc = get_value(record, cms_hcc_field)
        rx_hcc = get_value(record, rx_hcc_field)

        icd_records.append({
            "icd_code": icd_code,
            "description": record.get("Description", "").strip(),
            "condition_status": record.get("Condition status", "").strip(),
            "cms_hcc": str(cms_hcc).strip() if valid_number(cms_hcc) else None,
            "rx_hcc": str(rx_hcc).strip() if valid_number(rx_hcc) else None,
        })

    print(f"✅ Loaded {len(icd_records)} ICD records from MongoDB.")
    return icd_records

# === Global ICD Records ===
ICD_RECORDS = load_icd_data()

# === Classify a single record ===
def classify(record: Dict[str, Any]) -> Dict[str, Any]:
    if record["cms_hcc"]:
        return {
            "icd_code": record["icd_code"],
            "description": record["description"],
            "condition_status": record["condition_status"],
            "category": "CMS-HCC",
            "hcc_value": record["cms_hcc"],
        }

    if record["rx_hcc"]:
        return {
            "icd_code": record["icd_code"],
            "description": record["description"],
            "condition_status": record["condition_status"],
            "category": "RxHCC",
            "rxhcc_value": record["rx_hcc"],
        }

    return {
        "icd_code": record["icd_code"],
        "description": record["description"],
        "condition_status": record["condition_status"],
        "category": "ICD",
    }

# === Main Execution ===
if __name__ == "__main__":
    print("\n📊 Classifying ALL ICD codes from MongoDB:\n")

    all_classifications = [classify(rec) for rec in ICD_RECORDS]

    for result in all_classifications[:20]:  # print only first 20 for preview
        print(result)

    print(f"\n✅ Classified {len(all_classifications)} ICD records.")

    # ✅ Save to JSON file
    json_filename = "classified_icd_codes.json"
    with open(json_filename, "w", encoding="utf-8") as json_file:
        json.dump(all_classifications, json_file, indent=4, ensure_ascii=False)

    print(f"📁 Results saved to: {json_filename}")
