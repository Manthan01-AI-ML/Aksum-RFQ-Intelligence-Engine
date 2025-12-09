🔷 Aksum RFQ Intelligence Engine



An AI-powered vendor matching system for B2B procurement that uses Natural Language Processing and Semantic Search to intelligently match Request for Quotations (RFQs) with the most suitable vendors.

🚀 Features

🧠 NLP-Powered Extraction: Extracts materials, quantities, locations, timelines, and technical specs from unstructured RFQ text.

🔍 Semantic Search: FAISS-based vector search for intelligent, context-aware vendor matching.

📊 Multi-Factor Scoring: Combines semantic similarity with business rules (region, category, reliability).

💬 Explainable AI: Provides vendor-match justifications for transparency.

⚡ Real-time Processing: Sub-second response time for most RFQs.

📧 Multi-Channel Input: Supports email ingestion, file uploads, API webhooks, and manual text entry.

🏗️ Architecture
┌─────────────────────────────────────────────────────┐
│                    Input Layer                       │
│     Email | Upload | API | Manual Entry              │
└───────────────┬─────────────────────────────────────┘
                │
┌───────────────▼─────────────────────────────────────┐
│                 Processing Pipeline                  │
│ NLP Parser → Embeddings → Vector Search → Scoring   │
└───────────────┬─────────────────────────────────────┘
                │
┌───────────────▼─────────────────────────────────────┐
│                    Output Layer                      │
│    Dashboard | API Response | Notifications          │
└─────────────────────────────────────────────────────┘

🛠️ Technology Stack
Component	Technology
Backend API	FastAPI, Uvicorn
NLP Engine	NLTK, Custom Entity Recognition
Embeddings	Sentence-Transformers (384-dim)
Vector Search	FAISS
Frontend	Streamlit
LLM (Optional)	Google Gemini
📋 Prerequisites

Python 3.9+

8GB RAM minimum

2GB disk space

🔧 Installation
1. Clone the repository
git clone https://github.com/yourusername/aksum-rfq-engine.git
cd aksum-rfq-engine

2. Create virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

3. Install dependencies
pip install -r requirements.txt

4. Set up environment variables
cp .env.example .env


Edit .env and add your Gemini API key (optional).

5. Initialize the system
python setup.py

🚀 Usage
Start the API Server
python run_api.py


Runs at: http://localhost:8000

Start the Dashboard

In a new terminal:

python run_dashboard.py


Runs at: http://localhost:8501

📖 API Documentation

Available at:

➡️ http://localhost:8000/docs

Key Endpoints
Endpoint	Method	Description
/health	GET	Check system health
/rfq/parse	POST	Extract structured entities from RFQ text
/rfq/match	POST	Return ranked vendor matches
/rfq/explain	POST	Provide explanation for match score
Example Request
import requests

response = requests.post(
    "http://localhost:8000/rfq/match",
    json={
        "rfq_text": "Need 100 MT Fe500D TMT bars for Ghaziabad. Delivery in 7 days.",
        "top_k": 5
    }
)

print(response.json())

📊 Sample RFQ Processing
Input RFQ
We require 120 MT of Fe500D TMT bars for our construction project in Ghaziabad.
Delivery needed within 10 days. Payment terms: 30 days credit.

Extracted Information

Material: TMT

Quantity: 120 MT

Grade: Fe500D

Location: Ghaziabad

Timeline: 10 days

Payment Terms: 30 days credit

Output

Ranked list of matching vendors

Fit scores (0–100)

Detailed explanations

🔒 Security & Privacy

All sample vendor data is synthetic.

Production vendor data is not included.

.env contains API keys & secrets—never commit it.

Designed for isolated, secure deployments.

🏭 Production Deployment (Overview)

Production architecture (not included in this repo):

AWS: EKS, RDS, S3, ElastiCache

Advanced Features:

Real-time email ingestion

Queue-based processing

Notification engine

Security: OAuth2, VPC isolation, encrypted storage

Monitoring: Prometheus, Grafana, ELK

Scalability: 500+ RFQs/day with 99.9% uptime

📈 Performance Metrics

Parsing: <100 ms

Vector Search: <50 ms

Overall Response: <2 seconds

Accuracy: 94.6% (user-reported)

🤝 Contributing

This is a proprietary project.
For contributions or access, please contact the development team.

📝 License

Proprietary – All rights reserved

🙏 Acknowledgments

Built for Aksum – B2B Procurement Platform

📧 Contact

For questions, reach out to the development team.
