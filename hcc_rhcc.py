from typing import Any, Dict
from pymongo import MongoClient


class ICD_Codes:
    codes = []
    code_map = {}

    def __init__(self) -> None:

        client = MongoClient("mongodb://192.168.35.50:27017/")

        db = client["code-ez-ide-nitish"]
        collection = db["excel_records"]

        for item in collection.find({}):
            # Normalize keys: replace newlines with spaces or remove them
            normalized_item = {k.replace('\n', ' '): v for k, v in item.items()}
            self.codes.append(normalized_item)

        self.code_map = {item.get("Diagnosis Code"): item for item in self.codes}

    def get_code_info(self, code: str, year: str = None) -> Dict[str, Any]:

        code = code.upper()
        return self.code_map.get(code, {})


code = ICD_Codes()
print(code.get_code_info("D3A093"))