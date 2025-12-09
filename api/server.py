# server.py
# fastapi server for the rfq matching engine

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import sys
import os

# add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.matcher import Matcher
from src.explainer import Explainer
from src.rfq_parser import RFQParser
from src.vendor_manager import VendorManager

# create app
app = FastAPI(
    title="Aksum RFQ Matching Engine",
    description="AI powered RFQ to vendor matching",
    version="1.0.0"
)

# cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# global objects
matcher = None
explainer = None
parser = None
vendor_manager = None


# request models
class RFQRequest(BaseModel):
    rfq_text: str = Field(..., min_length=10)
    top_k: Optional[int] = Field(5, ge=1, le=10)

class ExplainRequest(BaseModel):
    rfq_text: str
    vendor_id: str
    use_llm: Optional[bool] = False


# startup
@app.on_event("startup")
async def startup():
    global matcher, explainer, parser, vendor_manager
    
    print("starting up...")
    
    matcher = Matcher()
    matcher.initialize()
    
    explainer = Explainer()
    parser = RFQParser()
    vendor_manager = VendorManager()
    
    print("ready!")


# endpoints
@app.get("/")
async def root():
    return {"message": "Aksum RFQ Matching Engine", "status": "running"}


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "matcher_ready": matcher.is_ready if matcher else False,
        "vendor_count": len(vendor_manager.get_all()) if vendor_manager else 0
    }


@app.post("/rfq/parse")
async def parse_rfq(request: RFQRequest):
    """parse rfq text and extract fields"""
    result = parser.parse(request.rfq_text)
    return result


@app.post("/rfq/match")
async def match_rfq(request: RFQRequest):
    """match rfq to vendors"""
    if not matcher or not matcher.is_ready:
        raise HTTPException(status_code=503, detail="matcher not ready")
    
    result = matcher.match(request.rfq_text, top_k=request.top_k)
    return result


@app.post("/rfq/explain")
async def explain_match(request: ExplainRequest):
    """explain a specific match"""
    # first get match result
    match_result = matcher.match(request.rfq_text, top_k=10)
    
    # find vendor
    vendor_match = None
    for m in match_result.get('matches', []):
        if m['vendor_id'] == request.vendor_id:
            vendor_match = m
            break
    
    if not vendor_match:
        raise HTTPException(status_code=404, detail="vendor not in results")
    
    # generate explanation
    parsed_rfq = {
        'parsed': match_result.get('parsed', {}),
        'summary': match_result.get('rfq_summary', '')
    }
    
    score_data = {
        'fit_score': vendor_match['fit_score'],
        'breakdown': vendor_match['breakdown']
    }
    
    explanation = explainer.explain(
        request.vendor_id,
        parsed_rfq,
        score_data,
        use_llm=request.use_llm
    )
    
    return {
        'vendor_id': vendor_match['vendor_id'],
        'vendor_name': vendor_match['vendor_name'],
        'fit_score': vendor_match['fit_score'],
        'explanation': explanation
    }


@app.get("/vendors")
async def get_vendors():
    """get all vendors"""
    vendors = vendor_manager.get_all()
    return {"vendors": vendors, "count": len(vendors)}


@app.get("/vendors/{vendor_id}")
async def get_vendor(vendor_id: str):
    """get single vendor"""
    vendor = vendor_manager.get_vendor(vendor_id)
    if not vendor:
        raise HTTPException(status_code=404, detail="vendor not found")
    return vendor


@app.post("/system/rebuild-index")
async def rebuild_index():
    """rebuild faiss index"""
    matcher.initialize(rebuild=True)
    return {"status": "index rebuilt"}