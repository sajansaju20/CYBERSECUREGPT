import re

# IPv4
IPV4_PATTERN = re.compile(
    r"\b(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
    r"(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}\b"
)

# URL
URL_PATTERN = re.compile(
    r"https?://[^\s]+",
    re.IGNORECASE
)

# Email
EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

# Domain
DOMAIN_PATTERN = re.compile(
    r"\b(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b"
)

# MD5
MD5_PATTERN = re.compile(
    r"\b[a-fA-F0-9]{32}\b"
)

# SHA1
SHA1_PATTERN = re.compile(
    r"\b[a-fA-F0-9]{40}\b"
)

# SHA256
SHA256_PATTERN = re.compile(
    r"\b[a-fA-F0-9]{64}\b"
)

# CVE
CVE_PATTERN = re.compile(
    r"CVE-\d{4}-\d{4,7}",
    re.IGNORECASE
)

# MITRE ATT&CK Technique
MITRE_PATTERN = re.compile(
    r"T\d{4}(?:\.\d{3})?",
    re.IGNORECASE
)