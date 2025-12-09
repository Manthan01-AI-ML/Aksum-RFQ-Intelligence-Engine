# rfq_parser.py
# parses rfq text using nlp and optionally llm

import json
import google.generativeai as genai
from src.text_processor import TextProcessor
from src.config import GEMINI_API_KEY, GEMINI_MODEL, MAX_TOKENS

# setup gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


class RFQParser:
    """
    parses rfq text to extract structured information
    uses rule-based extraction first, then llm if needed
    """
    
    def __init__(self):
        self.processor = TextProcessor()
        self.use_llm = bool(GEMINI_API_KEY)
        
        if self.use_llm:
            self.model = genai.GenerativeModel(GEMINI_MODEL)
    
    def parse_with_rules(self, text):
        """
        extract fields using rule based methods
        this is fast and uses no api calls
        """
        extracted = self.processor.process(text)
        
        # build structured result
        parsed = {
            'material': None,
            'quantity': None,
            'location': None,
            'timeline_days': None,
            'grade': None,
            'payment_terms': None
        }
        
        # get primary material
        materials = extracted.get('materials', [])
        if materials:
            parsed['material'] = materials[0]
        
        # get primary location
        locations = extracted.get('locations', [])
        if locations:
            parsed['location'] = locations[0]
        
        # get quantity
        quantities = extracted.get('quantities', [])
        if quantities:
            parsed['quantity'] = quantities[0]
        
        # get grade
        grades = extracted.get('grades', [])
        if grades:
            parsed['grade'] = grades[0]
        
        # timeline and payment
        parsed['timeline_days'] = extracted.get('timeline_days')
        parsed['payment_terms'] = extracted.get('payment_terms')
        
        return parsed, extracted.get('cleaned_text', text)
    
    def parse_with_llm(self, text):
        """
        use gemini to extract fields
        only called when rule based doesnt get enough info
        """
        if not self.use_llm:
            return None
        
        # short prompt to save tokens
        prompt = f"""Extract from this RFQ. Reply with JSON only:
{{"material":"type","quantity":number,"unit":"MT","location":"city","days":number,"grade":"grade","credit_days":number}}

RFQ: {text[:400]}"""
        
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=100,
                    temperature=0.1
                )
            )
            
            # clean response
            response_text = response.text.strip()
            
            # remove markdown if present
            if '```' in response_text:
                response_text = response_text.split('```')[1]
                if response_text.startswith('json'):
                    response_text = response_text[4:]
            
            data = json.loads(response_text)
            
            # convert to our format
            parsed = {
                'material': data.get('material'),
                'quantity': {'value': data.get('quantity'), 'unit': data.get('unit', 'MT')} if data.get('quantity') else None,
                'location': data.get('location'),
                'timeline_days': data.get('days'),
                'grade': data.get('grade'),
                'payment_terms': {'type': 'credit', 'days': data.get('credit_days')} if data.get('credit_days') else None
            }
            
            return parsed
            
        except Exception as e:
            print(f"llm parsing error: {e}")
            return None
    
    def generate_summary(self, parsed):
        """
        create a short summary of the rfq
        tries to do it without api call first
        """
        parts = []
        
        # quantity and material
        if parsed.get('quantity') and parsed.get('material'):
            q = parsed['quantity']
            parts.append(f"{q['value']} {q['unit']} {parsed['material']}")
        elif parsed.get('material'):
            parts.append(parsed['material'])
        
        # grade
        if parsed.get('grade'):
            parts.append(f"grade {parsed['grade']}")
        
        # location
        if parsed.get('location'):
            parts.append(f"in {parsed['location']}")
        
        # timeline
        if parsed.get('timeline_days'):
            parts.append(f"within {parsed['timeline_days']} days")
        
        if parts:
            return "Requirement: " + ", ".join(parts) + "."
        
        return "RFQ details extracted."
    
    def parse(self, rfq_text):
        """
        main parsing method
        returns parsed fields and summary
        """
        # step 1: try rule based first
        parsed, cleaned_text = self.parse_with_rules(rfq_text)
        
        # count how many fields we got
        filled = sum(1 for v in parsed.values() if v is not None)
        
        # step 2: if less than 3 fields, try llm
        method = 'rules'
        if filled < 3 and self.use_llm:
            llm_result = self.parse_with_llm(rfq_text)
            if llm_result:
                # fill in missing fields from llm
                for key, value in llm_result.items():
                    if parsed.get(key) is None and value is not None:
                        parsed[key] = value
                method = 'hybrid'
        
        # step 3: generate summary
        summary = self.generate_summary(parsed)
        
        return {
            'parsed': parsed,
            'summary': summary,
            'method': method,
            'cleaned_text': cleaned_text
        }


# testing
if __name__ == "__main__":
    parser = RFQParser()
    
    test = """
    Urgent: Need 150 MT Fe500D TMT for Noida site.
    Delivery required in 7 days.
    30 days credit.
    """
    
    result = parser.parse(test)
    print(f"Summary: {result['summary']}")
    print(f"Method: {result['method']}")
    print(f"Parsed: {result['parsed']}")