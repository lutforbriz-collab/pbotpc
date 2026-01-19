import re
from rapidfuzz import fuzz
from typing import List, Dict, Optional
from .models import ScrapedProduct, Product
from datetime import datetime

import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

class ProductProcessor:
    def __init__(self):
        # We will load existing products from DB in real usage
        self.cached_products = [] 
        
        # Configure Gemini
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
        else:
            print("⚠️ Warning: GEMINI_API_KEY not found. AI Judge will be disabled.")
            self.model = None

    def normalize_string(self, text: str) -> str:
        """Lowercase, remove special chars, normalize spaces."""
        if not text: return ""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', '', text)
        return " ".join(text.split())

    def detect_category(self, title: str) -> str:
        t = title.lower()
        # Laptop Series / Keywords
        if any(x in t for x in ["laptop", "notebook", "macbook", "ideapad", "thinkpad", "vivobook", "zenbook", "aspire", "probook", "elitebook", "vostro", "latitude", "inspiron", "legion", "pavilion", "envy", "spectre", "yogabook", "surface", "matebook"]):
            return "laptop"
        if "monitor" in t or "display" in t: return "monitor"
        if "desktop" in t or "pc" in t or "all-in-one" in t: return "desktop"
        if "router" in t: return "router"
        if "keyboard" in t: return "keyboard"
        if "mouse" in t: return "mouse"
        if "headphone" in t or "headset" in t or "earphone" in t or "airpods" in t: return "audio"
        if "speaker" in t: return "speaker"
        if "microphone" in t: return "microphone"
        if "processor" in t or "cpu" in t: return "cpu"
        if "graphics" in t or "gpu" in t or "rtx" in t or "gtx" in t: return "gpu"
        # Components last (as titles might mention them)
        if "power supply" in t or "psu" in t: return "psu"
        if "casing" in t or "case" in t: return "case"
        if "stand" in t: return "stand"
        if "ram" in t and "gb" in t: return "ram" # slightly stricter
        if "ssd" in t and ("gb" in t or "tb" in t): return "ssd"
        return "general"

    def extract_spec_signature(self, title: str, specs_text: str = "") -> Dict:
        """
        Extract key specs based on Category.
        Returns a dictionary used for Strict Filter matching.
        """
        combined = (title + " " + str(specs_text)).lower()
        category = self.detect_category(title)
        
        signature = {"category": category}

        # LAPTOP / DESKTOP
        if category in ["laptop", "desktop"]:
            # RAM
            ram = "unknown"
            ram_match = re.search(r'(\d+)\s*gb\s*(ram|memory|ddr)', combined)
            if ram_match: 
                val = int(ram_match.group(1))
                signature["ram"] = f"{val}gb"
                signature["ram_val"] = val
            
            # SSD
            ssd = "unknown"
            ssd_match = re.search(r'(\d+)\s*gb\s*(ssd|nvme)', combined)
            if ssd_match: 
                val = int(ssd_match.group(1))
                signature["ssd"] = f"{val}gb"
                signature["ssd_val"] = val # GB
            else:
                tb_match = re.search(r'(\d+)\s*tb\s*(ssd|nvme)', combined)
                if tb_match: 
                    val = int(tb_match.group(1))
                    signature["ssd"] = f"{val}tb"
                    signature["ssd_val"] = val * 1024 # Normalizing TB -> GB for sorting
            
            # CPU
            cpu = "unknown"
            # Intel
            if "i3" in combined: cpu = "i3"
            elif "i5" in combined: cpu = "i5"
            elif "i7" in combined: cpu = "i7"
            elif "i9" in combined: cpu = "i9"
            elif "celeron" in combined: cpu = "celeron"
            elif "pentium" in combined: cpu = "pentium"
            # AMD
            elif "ryzen 3" in combined: cpu = "ryzen 3"
            elif "ryzen 5" in combined: cpu = "ryzen 5"
            elif "ryzen 7" in combined: cpu = "ryzen 7"
            elif "ryzen 9" in combined: cpu = "ryzen 9"
            # Apple
            elif "m1" in combined: cpu = "m1"
            elif "m2" in combined: cpu = "m2"
            elif "m3" in combined: cpu = "m3"
            
            signature["cpu"] = cpu
            
        # MONITOR
        elif category == "monitor":
            # Size
            size_match = re.search(r'(\d+(\.\d+)?)[\s"-]*inch', combined)
            if size_match: 
                val = float(size_match.group(1))
                signature["size"] = f"{val}inch"
                signature["size_val"] = val
            
            # Refresh Rate
            hz_match = re.search(r'(\d+)\s*hz', combined)
            if hz_match: 
                val = int(hz_match.group(1))
                signature["hz"] = f"{val}hz"
                signature["hz_val"] = val

        # COMPONENT (RAM/SSD)
        elif category in ["ram", "ssd"]:
            cap_match = re.search(r'(\d+)\s*(gb|tb)', combined)
            if cap_match: signature["capacity"] = cap_match.group(1) + cap_match.group(2)

        return signature

    def extract_model_number(self, title: str, specs_text: str = "") -> Optional[str]:
        """
        Extract explicit model numbers (e.g. 15-fa1093dx, 82WQ00BKLK).
        Strategy: Check Title FIRST (cleaner), then Specs.
        """
        # Patterns: 
        # 1. HP/Del: 15-fa...
        # 2. Lenovo: 82WQ...
        # 3. Asus: GV301...
        # Avoid generic "Core i5", "13th Gen"
        patterns = [
            r'\b[A-Z0-9]{4,10}-[A-Z0-9]{4,10}\b', # General Hyphenated (15-fa1093dx)
            r'\b[A-Z0-9]{7,}\b' # Long AlphaNumeric (82WQ00BKLK)
        ]
        
        # 1. Search Title
        for pat in patterns:
            match = re.search(pat, title)
            if match:
                candidate = match.group(0)
                if self._is_valid_model(candidate): return candidate

        # 2. Search Specs (Fallback)
        if specs_text:
            for pat in patterns:
                match = re.search(pat, str(specs_text))
                if match:
                    candidate = match.group(0)
                    if self._is_valid_model(candidate): return candidate
                    
        return None

    def _is_valid_model(self, candidate: str) -> bool:
        if candidate.isdigit(): return False # Skip pure numbers
        if "GEN" in candidate.upper(): return False
        if "DDR" in candidate.upper(): return False
        if "RAM" in candidate.upper(): return False
        if "SSD" in candidate.upper(): return False
        if "HDD" in candidate.upper(): return False
        if "RPM" in candidate.upper(): return False
        return True

    def process_item(self, item: ScrapedProduct) -> Product:
        """
        Logic to Match or Create Golden Record
        """
        # 1. Extract Signature
        sig = self.extract_spec_signature(item.raw_title, item.raw_specs)
        model_num = self.extract_model_number(item.raw_title, item.raw_specs)
        
        best_score = 0
        best_match = None
        
        norm_title = self.normalize_string(item.raw_title)

        for prod in self.cached_products:
            # 0. SUPER MATCH: Model Number
            # If both have a model number and they match exactly -> 100% Match
            # Note: We don't store raw specs for Golden Records efficiently yet, 
            # so we check regex on master_title. Ideally we should store model_num in Product model.
            prod_model = self.extract_model_number(prod.master_title)
            
            if model_num and prod_model and model_num == prod_model:
                print(f"Super-Match (Model Number): {model_num}")
                best_match = prod
                best_score = 100
                break # Found it.
                
            prod_sig = prod.specs
            
            # STRICT CATEGORY CHECK
            if prod_sig.get("category") != sig.get("category"):
                continue

            # STRICT HARDWARE CHECK (Only if keys exist in both)
            mismatch = False
            for k, v in sig.items():
                if k in prod_sig and prod_sig[k] != "unknown" and v != "unknown":
                    if prod_sig[k] != v:
                        mismatch = True
                        break
            if mismatch: continue
            
            # Fuzzy Title Match
            score = fuzz.token_sort_ratio(norm_title, self.normalize_string(prod.master_title))
            
            if score > best_score:
                best_score = score
                best_match = prod

        # Decision Logic
        
        # 1. High Confidence Match
        if best_match and best_score > 85:
            print(f"Auto-Match: '{item.raw_title}' -> '{best_match.master_title}' (Score: {best_score})")
            best_match.scraped_product_ids.append(item.url)
            
            # UPDATE 1: Price Tracking
            if item.price:
                best_match.min_price = min(best_match.min_price, item.price)
                best_match.max_price = max(best_match.max_price, item.price)
                
            # UPDATE 2: Last Updated
            best_match.last_updated = datetime.utcnow()
            
            # UPDATE 3: Spec "Survivor" Strategy
            # Only upgrade specs if the field is NOT locked by the user
            if "specs" not in best_match.locked_fields:
                current_raw = best_match.specs.get("raw_text", "")
                current_len = len(str(current_raw))
                new_len = len(str(item.raw_specs))
                
                if new_len > current_len:
                    print(f"  Upgrading Specs: Found better description from {item.source_site}")
                    # We keep the extracted sig, but store the raw text for display/AI parsing
                    best_match.specs["raw_text"] = item.raw_specs  
            else:
                print(f"  Skipping Spec Upgrade: Specs are LOCKED by user.")
                
            return best_match
            
        # 2. Ambiguous Match -> Gemini Judge
        elif best_match and best_score > 60:
            print(f"Ambiguous ({best_score}%): Invoking Gemini Judge...")
            is_match = self.ask_gemini_judge(item.raw_title, best_match.master_title)
            if is_match:
                print(f"Gemini Judge: MATCH! Merging.")
                best_match.scraped_product_ids.append(item.url)
                
                # Update metadata on AI match too
                best_match.last_updated = datetime.utcnow()
                if item.price:
                    best_match.min_price = min(best_match.min_price, item.price)
                    best_match.max_price = max(best_match.max_price, item.price)
                
                return best_match
            else:
                print(f"Gemini Judge: DIFFERENT. Creating New.")

        # 3. No Match
        print(f"New Product: '{item.raw_title}' (Sig: {sig})")
        
        # Embed raw specs into the signature for future comparison/display
        sig["raw_text"] = item.raw_specs
        
        new_prod = Product(
            master_title=item.raw_title,
            brand="Unknown", 
            specs=sig,
            min_price=item.price or 0,
            max_price=item.price or 0,
            image_url=item.image_url,
            scraped_product_ids=[item.url],
            last_updated=datetime.utcnow()
        )
        self.cached_products.append(new_prod)
        return new_prod

    def ask_gemini_judge(self, title1: str, title2: str) -> bool:
        """
        Ask Gemini if two titles match.
        """
        if not self.model:
            return False # Default to conservative "No" if AI is missing

        try:
            prompt = f"""
            Act as an e-commerce expert.
            Product A: "{title1}"
            Product B: "{title2}"
            
            Are these 100% the same laptop model (ignoring minor color differences)?
            Answer ONLY with "YES" or "NO".
            """
            import time
            time.sleep(4) # Rate limit for Free Tier (15 RPM)
            response = self.model.generate_content(prompt)
            answer = response.text.strip().upper()
            return "YES" in answer
        except Exception as e:
            print(f"Gemini Error: {e}")
            return False
 

