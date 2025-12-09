# matcher.py
# main matching engine that brings everything together

from src.rfq_parser import RFQParser
from src.vendor_manager import VendorManager
from src.embeddings import EmbeddingService
from src.config import WEIGHTS, DEFAULT_TOP_K


class Matcher:
    """
    main matching engine
    combines semantic similarity with business rules
    """
    
    def __init__(self):
        self.parser = RFQParser()
        self.vendor_manager = VendorManager()
        self.embedding_service = EmbeddingService()
        
        self.weights = WEIGHTS
        self.is_ready = False
    
    def initialize(self, rebuild=False):
        """
        initialize the matcher
        loads or builds the faiss index
        """
        # try to load existing index
        if not rebuild and self.embedding_service.load_index():
            self.is_ready = True
            return True
        
        # build new index
        print("building new index...")
        
        profiles = {}
        for vendor in self.vendor_manager.get_all():
            vendor_id = vendor['id']
            profile = self.vendor_manager.create_profile_text(vendor)
            profiles[vendor_id] = profile
        
        if self.embedding_service.build_index(profiles):
            self.embedding_service.save_index()
            self.is_ready = True
            return True
        
        return False
    
    def calculate_score(self, vendor_id, parsed_rfq, semantic_score):
        """
        calculate overall fit score for a vendor
        combines multiple signals
        """
        parsed = parsed_rfq.get('parsed', {})
        
        scores = {
            'semantic': semantic_score
        }
        
        # region match
        location = parsed.get('location')
        scores['region'] = self.vendor_manager.check_region_match(vendor_id, location)
        
        # material match
        material = parsed.get('material')
        scores['material'] = self.vendor_manager.check_material_match(vendor_id, material)
        
        # quantity and timeline (combined into reliability)
        quantity = parsed.get('quantity')
        qty_score = self.vendor_manager.check_quantity_fit(vendor_id, quantity)
        
        timeline = parsed.get('timeline_days')
        time_score = self.vendor_manager.check_timeline_fit(vendor_id, timeline)
        
        # add on-time rate
        vendor = self.vendor_manager.get_vendor(vendor_id)
        on_time = (vendor.get('on_time_rate', 80) / 100) if vendor else 0.8
        
        scores['reliability'] = (qty_score + time_score + on_time) / 3
        
        # weighted sum
        final = 0
        for key, weight in self.weights.items():
            final += weight * scores.get(key, 0)
        
        # scale to 0-100
        final = min(100, max(0, final * 100))
        
        return {
            'fit_score': round(final, 1),
            'breakdown': {
                'semantic': round(scores['semantic'] * 100, 1),
                'region': round(scores['region'] * 100, 1),
                'material': round(scores['material'] * 100, 1),
                'reliability': round(scores['reliability'] * 100, 1)
            }
        }
    
    def match(self, rfq_text, top_k=None):
        """
        main method to match rfq to vendors
        """
        if not self.is_ready:
            raise Exception("matcher not initialized")
        
        top_k = top_k or DEFAULT_TOP_K
        
        # step 1: parse rfq
        parsed_rfq = self.parser.parse(rfq_text)
        
        # step 2: semantic search
        query_text = parsed_rfq.get('summary', rfq_text)
        candidates = self.embedding_service.search(query_text, top_k=top_k * 2)
        
        # step 3: score each candidate
        results = []
        
        for vendor_id, distance in candidates:
            # convert distance to similarity
            similarity = self.embedding_service.distance_to_similarity(distance)
            
            # calculate full score
            score_data = self.calculate_score(vendor_id, parsed_rfq, similarity)
            
            # get vendor info
            vendor = self.vendor_manager.get_vendor(vendor_id)
            
            results.append({
                'vendor_id': vendor_id,
                'vendor_name': vendor.get('name', 'Unknown') if vendor else 'Unknown',
                'fit_score': score_data['fit_score'],
                'breakdown': score_data['breakdown'],
                'vendor_info': vendor
            })
        
        # step 4: sort by fit score
        results.sort(key=lambda x: x['fit_score'], reverse=True)
        results = results[:top_k]
        
        return {
            'rfq_summary': parsed_rfq.get('summary', ''),
            'parsed': parsed_rfq.get('parsed', {}),
            'matches': results
        }


# test
if __name__ == "__main__":
    matcher = Matcher()
    matcher.initialize()
    
    test_rfq = """
    Need 100 MT Fe500D TMT bars for Ghaziabad site.
    Delivery in 7 days. 30 days credit.
    """
    
    result = matcher.match(test_rfq, top_k=3)
    
    print(f"Summary: {result['rfq_summary']}")
    print("\nTop Matches:")
    for m in result['matches']:
        print(f"  {m['vendor_name']}: {m['fit_score']}/100")