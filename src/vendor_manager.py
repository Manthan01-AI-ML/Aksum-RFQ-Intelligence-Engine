# vendor_manager.py
# handles loading and querying vendor data

import json
from src.config import VENDOR_FILE
from src.utils import load_json


class VendorManager:
    """
    manages vendor data
    provides methods to search and filter vendors
    """
    
    def __init__(self):
        self.vendors = {}
        self.load_vendors()
    
    def load_vendors(self):
        """load vendors from json file"""
        data = load_json(VENDOR_FILE)
        
        if data and 'vendors' in data:
            for vendor in data['vendors']:
                self.vendors[vendor['id']] = vendor
            print(f"loaded {len(self.vendors)} vendors")
        else:
            print("no vendors loaded")
    
    def get_vendor(self, vendor_id):
        """get single vendor by id"""
        return self.vendors.get(vendor_id)
    
    def get_all(self):
        """get all vendors as list"""
        return list(self.vendors.values())
    
    def get_ids(self):
        """get all vendor ids"""
        return list(self.vendors.keys())
    
    def create_profile_text(self, vendor):
        """
        create text description of vendor for embedding
        this is what we'll use for semantic matching
        """
        parts = []
        
        # name and materials
        materials = ', '.join(vendor.get('materials', []))
        parts.append(f"{vendor['name']} supplies {materials}")
        
        # grades
        grades = vendor.get('grades', [])
        if grades:
            parts.append(f"grades: {', '.join(grades)}")
        
        # regions
        regions = vendor.get('regions', [])
        if regions:
            parts.append(f"serving {', '.join(regions)}")
        
        # capacity
        min_ord = vendor.get('min_order', 0)
        max_ord = vendor.get('max_order', 0)
        unit = vendor.get('unit', 'MT')
        if min_ord and max_ord:
            parts.append(f"order size {min_ord}-{max_ord} {unit}")
        
        # lead time
        lead = vendor.get('lead_time_days', 0)
        if lead:
            parts.append(f"delivery in {lead} days")
        
        # reliability
        on_time = vendor.get('on_time_rate', 0)
        if on_time:
            parts.append(f"{on_time}% on-time rate")
        
        # notes
        notes = vendor.get('notes', '')
        if notes:
            parts.append(notes)
        
        return '. '.join(parts)
    
    def check_region_match(self, vendor_id, location):
        """check if vendor serves a location"""
        vendor = self.vendors.get(vendor_id)
        if not vendor or not location:
            return 0
        
        regions = [r.lower() for r in vendor.get('regions', [])]
        location_lower = location.lower()
        
        # direct match
        if location_lower in regions:
            return 1
        
        # partial match
        for region in regions:
            if location_lower in region or region in location_lower:
                return 0.8
        
        return 0
    
    def check_material_match(self, vendor_id, material):
        """check if vendor supplies a material"""
        vendor = self.vendors.get(vendor_id)
        if not vendor or not material:
            return 0
        
        materials = [m.lower() for m in vendor.get('materials', [])]
        material_lower = material.lower()
        
        if material_lower in materials:
            return 1
        
        # check related materials
        related = {
            'tmt': ['steel', 'rebar'],
            'steel': ['tmt', 'rebar', 'structural'],
            'cement': ['opc', 'ppc'],
            'polymer': ['hdpe', 'ldpe', 'pvc']
        }
        
        for m in materials:
            if m in related.get(material_lower, []):
                return 0.7
        
        return 0
    
    def check_quantity_fit(self, vendor_id, quantity):
        """check if vendor can handle the quantity"""
        vendor = self.vendors.get(vendor_id)
        if not vendor or not quantity:
            return 0.5  # unknown
        
        qty_value = quantity.get('value', 0) if isinstance(quantity, dict) else quantity
        
        min_ord = vendor.get('min_order', 0)
        max_ord = vendor.get('max_order', float('inf'))
        
        if min_ord <= qty_value <= max_ord:
            return 1.0
        elif qty_value < min_ord:
            return max(0.3, qty_value / min_ord)
        else:
            return 0.6  # can probably do multiple deliveries
    
    def check_timeline_fit(self, vendor_id, required_days):
        """check if vendor can meet timeline"""
        vendor = self.vendors.get(vendor_id)
        if not vendor or not required_days:
            return 0.5
        
        lead_time = vendor.get('lead_time_days', 0)
        
        if lead_time <= required_days:
            return 1.0
        else:
            gap = lead_time - required_days
            if gap <= 2:
                return 0.8
            elif gap <= 5:
                return 0.5
            else:
                return 0.2


# test
if __name__ == "__main__":
    manager = VendorManager()
    
    # test profile
    vendor = manager.get_vendor('AKS-V001')
    if vendor:
        profile = manager.create_profile_text(vendor)
        print(f"Profile: {profile}")
        
        # test matching
        print(f"\nRegion match (Ghaziabad): {manager.check_region_match('AKS-V001', 'Ghaziabad')}")
        print(f"Material match (tmt): {manager.check_material_match('AKS-V001', 'tmt')}")