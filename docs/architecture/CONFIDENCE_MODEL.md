# Confidence Model (Stage 5.1)

Confidence bands:
- Very High: 90-100%
- High: 75-89%
- Medium: 60-74%
- Low: <60%

Low-confidence causes are labeled "Possible Cause" and `definitive=false`.
Confidence sources: evidence match 40%, cluster consistency 30%, historical pattern strength 20%, rule certainty 10%.
Implementation: `backend/root_cause/taxonomy.py`.
