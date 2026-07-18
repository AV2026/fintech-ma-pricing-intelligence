"""
Central configuration. Do NOT commit real secrets here — load from
environment variables. A .env file (gitignored) is the recommended
local pattern; use python-dotenv if you want automatic loading.
"""

import os

# SEC requires a descriptive User-Agent on every request:
# "Sample Company Name AdminContact@sample.com"
SEC_USER_AGENT = os.environ.get("SEC_USER_AGENT", "YourName your.email@example.com")

# Set one of these depending on which extractor backend ai_extractor.py uses.
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

# Deal discovery window
DEAL_LOOKBACK_YEARS = int(os.environ.get("DEAL_LOOKBACK_YEARS", "5"))
