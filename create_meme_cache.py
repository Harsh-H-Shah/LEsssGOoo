import json
import hashlib
import shutil
from pathlib import Path

CACHE_DIR = Path("pipeline/meshy/cache")
# Maps description -> existing cached description (so we reuse OBJ without API).
# Left = what the app sends (e.g. from suggestion labels); right = cache we have.
MAPPINGS = {
    # Original meme mappings
    "(low poly, cartoon) doge meme": "(low poly, cartoon) mushroom",
    "(low poly, cartoon) gigachad face": "(low poly, cartoon) small house",
    "(low poly, cartoon) pepe the frog": "(low poly, cartoon) mug",
    "(low poly, cartoon) stonks arrow chart": "(low poly, cartoon) banana",
    "(low poly, cartoon) this is fine dog": "(low poly, cartoon) small dragon",
    "(low poly, cartoon) shrek": "(low poly, cartoon) minecraft creeper",
    "(low poly, cartoon) amogus imposter sus": "(low poly, cartoon) castle tower",
    # Suggestion buttons (no API key): reuse existing cache so app works offline
    "(low poly, cartoon) chair": "(low poly, cartoon) small house",
    "(low poly, cartoon) table": "(low poly, cartoon) small house",
    "(low poly, cartoon) sword": "(low poly, cartoon) small dragon",
    "(low poly, cartoon) cup": "(low poly, cartoon) mug",
    "(low poly, cartoon) box": "(low poly, cartoon) castle tower",
    "(low poly, cartoon) f1 car": "(low poly, cartoon) formula one race car",
}

def get_hash(desc):
    return hashlib.md5(f"{desc}|sculpture".encode()).hexdigest()

for new_desc, old_desc in MAPPINGS.items():
    old_hash = get_hash(old_desc)
    new_hash = get_hash(new_desc)
    
    old_json = CACHE_DIR / f"{old_hash}.json"
    old_obj = CACHE_DIR / f"{old_hash}.obj"
    
    new_json = CACHE_DIR / f"{new_hash}.json"
    new_obj = CACHE_DIR / f"{new_hash}.obj"
    
    if old_json.exists() and old_obj.exists():
        with open(old_json, "r") as f:
            data = json.load(f)
        
        data["description"] = new_desc
        data["task_id"] = new_hash
        data["original_path"] = f"/tmp/lesssgooo/{new_hash}.obj"
        
        with open(new_json, "w") as f:
            json.dump(data, f, indent=2)
            
        shutil.copy2(old_obj, new_obj)
        print(f"Mapped '{new_desc}' -> '{old_desc}' (Hash {new_hash})")
    else:
        print(f"Missing '{old_desc}' (Hash {old_hash})")
