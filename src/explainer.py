# explainer.py
# generates explanations for why a vendor matches an rfq

import google.generativeai as genai
from src.vendor_manager import VendorManager
from src.config import GEMINI_API_KEY, GEMINI_MODEL

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


class Explainer:
    """
    generates human readable explanations for vendor matches
    """
    
    def __init__(self):
        self.vendor_manager = VendorManager()
        self.use_llm = bool(GEMINI_API_KEY)
        
        if self.use_llm:
            self.model = genai.GenerativeModel(GEMINI_MODEL)
    
    def explain_rule_based(self, vendor_id, parsed_rfq, score_data):
        """
        generate explanation using rules (no api call)
        """
        vendor = self.vendor_manager.get_vendor(vendor_id)
        parsed = parsed_rfq.get('parsed', {})
        breakdown = score_data.get('breakdown', {})
        
        if not vendor:
            return "vendor information not available"
        
        reasons = []
        
        # material
        if breakdown.get('material', 0) >= 70:
            materials = ', '.join(vendor.get('materials', []))
            reasons.append(f"supplies {materials}")
        
        # region
        if breakdown.get('region', 0) >= 70:
            location = parsed.get('location', '')
            reasons.append(f"serves {location} region")
        
        # reliability/performance
        on_time = vendor.get('on_time_rate', 0)
        if on_time >= 90:
            reasons.append(f"excellent reliability ({on_time}% on-time)")
        elif on_time >= 85:
            reasons.append(f"good reliability ({on_time}% on-time)")
        
        # lead time
        lead = vendor.get('lead_time_days', 0)
        req_days = parsed.get('timeline_days')
        if req_days and lead <= req_days:
            reasons.append(f"can deliver in {lead} days")
        
        # quantity
        quantity = parsed.get('quantity')
        if quantity:
            qty_val = quantity.get('value', 0)
            min_ord = vendor.get('min_order', 0)
            max_ord = vendor.get('max_order', 0)
            if min_ord <= qty_val <= max_ord:
                reasons.append(f"handles orders of {qty_val} {quantity.get('unit', 'MT')}")
        
        # build explanation
        name = vendor.get('name', 'This vendor')
        
        if not reasons:
            return f"{name} is a potential match based on profile similarity."
        
        if len(reasons) == 1:
            explanation = f"{name} is recommended because they {reasons[0]}."
        elif len(reasons) == 2:
            explanation = f"{name} is recommended because they {reasons[0]} and {reasons[1]}."
        else:
            explanation = f"{name} is recommended because they {', '.join(reasons[:-1])}, and {reasons[-1]}."
        
        return explanation
    
    def explain_with_llm(self, vendor_id, parsed_rfq, score_data):
        """
        generate explanation using llm
        keeps prompt short to save tokens
        """
        if not self.use_llm:
            return self.explain_rule_based(vendor_id, parsed_rfq, score_data)
        
        vendor = self.vendor_manager.get_vendor(vendor_id)
        if not vendor:
            return "vendor information not available"
        
        # minimal prompt
        prompt = f"""Write 2 sentences explaining why this vendor is good for the RFQ.

RFQ: {parsed_rfq.get('summary', 'material requirement')}

Vendor: {vendor.get('name')}
Materials: {', '.join(vendor.get('materials', []))}
Regions: {', '.join(vendor.get('regions', [])[:3])}
Lead time: {vendor.get('lead_time_days')} days
On-time: {vendor.get('on_time_rate')}%
Score: {score_data.get('fit_score')}/100"""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=80,
                    temperature=0.3
                )
            )
            return response.text.strip()
        except Exception as e:
            print(f"llm explain error: {e}")
            return self.explain_rule_based(vendor_id, parsed_rfq, score_data)
    
    def explain(self, vendor_id, parsed_rfq, score_data, use_llm=False):
        """
        main method to generate explanation
        """
        if use_llm:
            return self.explain_with_llm(vendor_id, parsed_rfq, score_data)
        else:
            return self.explain_rule_based(vendor_id, parsed_rfq, score_data)
    
    def explain_all_matches(self, match_result, use_llm=False):
        """
        generate explanations for all matches in result
        """
        explanations = []
        
        parsed_rfq = {
            'parsed': match_result.get('parsed', {}),
            'summary': match_result.get('rfq_summary', '')
        }
        
        for match in match_result.get('matches', []):
            score_data = {
                'fit_score': match.get('fit_score'),
                'breakdown': match.get('breakdown', {})
            }
            
            explanation = self.explain(
                match.get('vendor_id'),
                parsed_rfq,
                score_data,
                use_llm=use_llm
            )
            
            explanations.append({
                'vendor_id': match.get('vendor_id'),
                'vendor_name': match.get('vendor_name'),
                'fit_score': match.get('fit_score'),
                'explanation': explanation
            })
        
        return explanations


# test
if __name__ == "__main__":
    explainer = Explainer()
    
    # mock data
    parsed_rfq = {
        'parsed': {
            'material': 'tmt',
            'location': 'Ghaziabad',
            'quantity': {'value': 100, 'unit': 'MT'},
            'timeline_days': 10
        },
        'summary': '100 MT TMT in Ghaziabad within 10 days'
    }
    
    score_data = {
        'fit_score': 85,
        'breakdown': {
            'semantic': 75,
            'region': 100,
            'material': 100,
            'reliability': 90
        }
    }
    
    explanation = explainer.explain('AKS-V001', parsed_rfq, score_data)
    print(f"Explanation: {explanation}")