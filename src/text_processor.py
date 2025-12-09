# text_processor.py
# handles all text cleaning and basic nlp tasks

import re
import string

# try to import nltk, but dont crash if not available
try:
    import nltk
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.corpus import stopwords
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False
    print("nltk not available, using basic processing")


class TextProcessor:
    """
    cleans and processes rfq text
    extracts basic entities like quantities, locations, materials
    """
    
    def __init__(self):
        # common email signature words to remove
        self.signature_words = [
            'regards', 'thanks', 'thank you', 'best', 'sincerely',
            'cheers', 'warm regards', 'kind regards'
        ]
        
        # indian cities we care about
        self.cities = [
            'delhi', 'mumbai', 'bangalore', 'bengaluru', 'chennai', 
            'kolkata', 'hyderabad', 'pune', 'ahmedabad', 'ghaziabad',
            'noida', 'greater noida', 'gurgaon', 'gurugram', 'faridabad',
            'lucknow', 'jaipur', 'chandigarh', 'indore', 'bhopal',
            'nagpur', 'surat', 'vadodara', 'kochi', 'coimbatore',
            'vizag', 'visakhapatnam', 'patna', 'ranchi', 'bhubaneswar',
            'guwahati', 'ludhiana', 'amritsar', 'jodhpur', 'udaipur',
            'nashik', 'aurangabad', 'rajkot', 'kota', 'ajmer',
            'jalandhar', 'patiala', 'meerut', 'raipur', 'jabalpur'
        ]
        
        # materials we deal with
        self.material_keywords = {
            'tmt': ['tmt', 'tmt bars', 'tmt bar', 'rebar', 'reinforcement'],
            'steel': ['steel', 'ms steel', 'mild steel', 'structural steel'],
            'cement': ['cement', 'opc', 'ppc', 'portland cement'],
            'polymer': ['polymer', 'hdpe', 'ldpe', 'pvc', 'plastic', 'pp'],
            'iron': ['iron', 'cast iron', 'pig iron']
        }
        
        # grade patterns
        self.grade_patterns = [
            r'fe\s?500\s?d?',
            r'fe\s?550\s?d?',
            r'fe\s?415',
            r'opc\s?43',
            r'opc\s?53',
            r'ppc',
            r'is\s?\d{4}',
            r'ss\s?304',
            r'ss\s?316',
            r'hdpe',
            r'ldpe',
        ]
    
    def clean_text(self, text):
        """
        remove signatures, extra whitespace, etc
        """
        if not text:
            return ""
        
        # convert to lowercase for processing
        text_lower = text.lower()
        
        # find where signature might start
        signature_pos = len(text)
        for word in self.signature_words:
            pos = text_lower.find(word)
            if pos != -1 and pos < signature_pos:
                # check if its near end (last 30% of text)
                if pos > len(text) * 0.7:
                    signature_pos = pos
        
        # remove signature part
        text = text[:signature_pos]
        
        # clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text
    
    def extract_quantities(self, text):
        """
        find quantity mentions like 120 MT, 50 tons, etc
        """
        quantities = []
        
        # pattern for number + unit
        pattern = r'(\d+(?:\.\d+)?)\s*(MT|mt|tons?|tonnes?|kg|KG|units?|pcs?|pieces?)'
        
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        for value, unit in matches:
            quantities.append({
                'value': float(value),
                'unit': unit.upper()
            })
        
        return quantities
    
    def extract_locations(self, text):
        """
        find city names in text
        """
        text_lower = text.lower()
        found = []
        
        for city in self.cities:
            if city in text_lower:
                # capitalize properly
                found.append(city.title())
        
        return found
    
    def extract_materials(self, text):
        """
        find material types mentioned
        """
        text_lower = text.lower()
        found = []
        
        for material, keywords in self.material_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    if material not in found:
                        found.append(material)
                    break
        
        return found
    
    def extract_grades(self, text):
        """
        find grade specifications like Fe500D, OPC53, etc
        """
        found = []
        text_lower = text.lower()
        
        for pattern in self.grade_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                # clean up and uppercase
                grade = match.replace(' ', '').upper()
                if grade not in found:
                    found.append(grade)
        
        return found
    
    def extract_timeline(self, text):
        """
        find delivery timeline mentions
        """
        text_lower = text.lower()
        
        # patterns like "within 10 days", "10 days", "2 weeks"
        patterns = [
            (r'within\s+(\d+)\s*days?', 1),
            (r'(\d+)\s*days?\s*(?:delivery|timeline|time)', 1),
            (r'(\d+)\s*weeks?', 7),  # multiply by 7 for days
            (r'in\s+(\d+)\s*days?', 1),
        ]
        
        for pattern, multiplier in patterns:
            match = re.search(pattern, text_lower)
            if match:
                days = int(match.group(1)) * multiplier
                return days
        
        return None
    
    def extract_payment_terms(self, text):
        """
        find payment/credit terms
        """
        text_lower = text.lower()
        
        # look for credit days
        pattern = r'(\d+)\s*days?\s*credit'
        match = re.search(pattern, text_lower)
        if match:
            return {
                'type': 'credit',
                'days': int(match.group(1))
            }
        
        # check for advance/cod
        if 'advance' in text_lower:
            return {'type': 'advance', 'days': 0}
        
        if 'cod' in text_lower or 'cash on delivery' in text_lower:
            return {'type': 'cod', 'days': 0}
        
        return None
    
    def process(self, text):
        """
        main method - clean text and extract all entities
        """
        cleaned = self.clean_text(text)
        
        extracted = {
            'cleaned_text': cleaned,
            'quantities': self.extract_quantities(text),
            'locations': self.extract_locations(text),
            'materials': self.extract_materials(text),
            'grades': self.extract_grades(text),
            'timeline_days': self.extract_timeline(text),
            'payment_terms': self.extract_payment_terms(text)
        }
        
        return extracted


# quick test
if __name__ == "__main__":
    processor = TextProcessor()
    
    test = """
    We need 120 MT of Fe500D TMT bars for our project in Ghaziabad.
    Delivery within 10 days please. 30 days credit terms.
    
    Thanks,
    Rahul
    """
    
    result = processor.process(test)
    print("Extracted:")
    for key, value in result.items():
        if key != 'cleaned_text':
            print(f"  {key}: {value}")