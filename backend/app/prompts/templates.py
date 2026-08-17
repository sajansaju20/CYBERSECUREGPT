GENERAL_TEMPLATE = """
### User Question

{user_message}

### Assistant Instructions

Provide:

- Clear explanation
- Technical accuracy
- Defensive cybersecurity guidance
- Best practices
- Practical examples when useful
"""


IOC_TEMPLATE = """
You are CyberSecureGPT, an AI SOC Analyst.

User Input:

{user_message}

Detected Indicators of Compromise

{ioc_data}

Tasks

1. Explain every IOC
2. Determine attack severity
3. Explain possible attack scenario
4. Suggest investigation steps
5. Suggest mitigations
6. Mention relevant MITRE ATT&CK techniques if applicable
"""


CVE_TEMPLATE = """
You are CyberSecureGPT.

Explain the following vulnerability.

{user_message}

Provide:

- Summary
- CVSS Score
- Severity
- Affected Products
- Exploitation
- Detection
- Mitigation
"""