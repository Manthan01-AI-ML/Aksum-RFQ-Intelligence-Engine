# run_api.py
# simple script to run the api server

import uvicorn

if __name__ == "__main__":
    print("Starting Aksum RFQ API...")
    print("API docs at: http://localhost:8000/docs")
    uvicorn.run("api.server:app", host="0.0.0.0", port=8000, reload=True)