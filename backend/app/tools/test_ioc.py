import asyncio

from app.tools.ioc_tool import IOCTool


sample = """
Visit https://evil.com/login

Email:
admin@evil.com

IP:
192.168.1.100

MD5:
44d88612fea8a8f36de82e1278abb02f

SHA1:
da39a3ee5e6b4b0d3255bfef95601890afd80709

SHA256:
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

CVE:
CVE-2024-4577

MITRE:
T1059
"""

tool = IOCTool()

result = asyncio.run(tool.execute(sample))

print(result.data)