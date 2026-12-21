# WeatherPulse MCP

Python 3.11+. Install: python -m pip install -r requirements.txt.
Set WEATHER_API_URL in the process environment (the .env.example is documentation, not automatically loaded).
Optional MAX_MCP_READINGS defaults to 10000. Run python server.py for stdio or fastmcp run server.py:mcp --transport http --host 127.0.0.1 --port 8001 for local HTTP.
All tools use public GET endpoints. Dates are inclusive UTC. Reports are structured data; rendering belongs to the LLM client. Threshold anomalies are not forecasts. Large periods must be narrowed; no silent truncation. Period comparisons use separate watermarks. Horizon deployment and access controls belong to SDD-006; do not expose the local HTTP server publicly without review.
Run tests: python -m unittest discover -s tests -v.
Dependency installation and MCP transport compatibility still require QA.
