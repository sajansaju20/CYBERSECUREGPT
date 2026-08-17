from app.tools.base import BaseTool
from app.tools.models import ToolResult

from app.tools.patterns import *

class IOCTool(BaseTool):

    @property
    def name(self):
        return "ioc"

    @property
    def description(self):
        return "IOC Extractor"

    async def execute(self, query: str):

        result = {
            "ipv4": sorted(set(IPV4_PATTERN.findall(query))),
            "urls": sorted(set(URL_PATTERN.findall(query))),
            "emails": sorted(set(EMAIL_PATTERN.findall(query))),
            "domains": sorted(set(DOMAIN_PATTERN.findall(query))),
            "md5": sorted(set(MD5_PATTERN.findall(query))),
            "sha1": sorted(set(SHA1_PATTERN.findall(query))),
            "sha256": sorted(set(SHA256_PATTERN.findall(query))),
            "cves": sorted(set(CVE_PATTERN.findall(query))),
            "mitre": sorted(set(MITRE_PATTERN.findall(query))),
        }

        return ToolResult(
            success=True,
            tool=self.name,
            data=result,
            message="IOC extraction completed."
        )