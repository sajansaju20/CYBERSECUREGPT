"""
CyberSecureGPT Defensive Linux and Security Command Catalog
Contains structured metadata, syntax, examples, expected output, and authorization warnings.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class CommandEntry(BaseModel):
    name: str
    category: str
    description: str
    syntax: str
    example: str
    expected_output: str
    interpretation: str
    security_relevance: str
    risk_level: str = "SAFE"  # SAFE | CAUTION | REQUIRES_AUTHORIZATION
    authorization_required: bool = False
    aliases: List[str] = []


COMMAND_CATALOG: Dict[str, CommandEntry] = {
    "ss": CommandEntry(
        name="ss",
        category="network",
        description="Investigate active network sockets, listening ports, and established TCP/UDP connections.",
        syntax="ss [options]",
        example="ss -tuln",
        expected_output="Netid  State   Recv-Q  Send-Q   Local Address:Port   Peer Address:Port\ntcp    LISTEN  0       128            0.0.0.0:22               0.0.0.0:*\ntcp    LISTEN  0       511          127.0.0.1:8000             0.0.0.0:*",
        interpretation="Shows ports currently listening for inbound traffic. Port 22 indicates OpenSSH server, port 8000 indicates local web service.",
        security_relevance="Essential for identifying unauthorized exposed services and verifying network service bindings (0.0.0.0 vs 127.0.0.1).",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["socket statistics", "open ports", "listening ports", "active connections"],
    ),
    "netstat": CommandEntry(
        name="netstat",
        category="network",
        description="Legacy network statistics tool for monitoring network connections, routing tables, and interface stats.",
        syntax="netstat [options]",
        example="netstat -tlpn",
        expected_output="Proto Recv-Q Send-Q Local Address           Foreign Address         State       PID/Program name\ntcp        0      0 0.0.0.0:22              0.0.0.0:*               LISTEN      842/sshd",
        interpretation="Displays active TCP listening ports and the exact PID/program name owning the socket.",
        security_relevance="Useful for older Linux systems where 'ss' is not installed to map ports to process IDs.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["network stats", "legacy open ports", "port mapping"],
    ),
    "ps": CommandEntry(
        name="ps",
        category="process",
        description="Report a snapshot of currently running system processes.",
        syntax="ps [options]",
        example="ps aux --sort=-%mem | head -n 10",
        expected_output="USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND\nroot         1  0.0  0.1 168348 11244 ?        Ss   08:00   0:01 /sbin/init\nwww-data   452  0.5  2.4 458920 98320 ?        S    08:15   0:12 python3 app.py",
        interpretation="Lists processes sorted by memory consumption with owner UID and executed command line.",
        security_relevance="Critical for spotting anomalous background processes, cryptominers, reverse shells, and unauthorized daemons.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["processes", "running tasks", "process list", "task manager"],
    ),
    "top": CommandEntry(
        name="top",
        category="process",
        description="Real-time dynamic view of active system tasks and CPU/memory utilization.",
        syntax="top",
        example="top -b -n 1",
        expected_output="top - 12:00:01 up 4 days,  2 users,  load average: 0.15, 0.10, 0.05\nTasks: 142 total,   1 running, 141 sleeping\n%Cpu(s):  2.1 us,  0.8 sy,  0.0 ni, 97.1 id",
        interpretation="Provides system load averages and active resource consumers.",
        security_relevance="Identifies sudden CPU spikes caused by ransomware encryption loops or denial-of-service floods.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["system monitor", "cpu usage", "resource monitor"],
    ),
    "journalctl": CommandEntry(
        name="journalctl",
        category="system_logs",
        description="Query and inspect systemd journal logs for service crashes, authentication events, and kernel messages.",
        syntax="journalctl [options]",
        example="journalctl -u sshd -n 20 --no-pager",
        expected_output="Aug 17 10:15:22 server sshd[1245]: Failed password for invalid user admin from 192.168.1.50 port 48212 ssh2\nAug 17 10:15:25 server sshd[1245]: Connection closed by 192.168.1.50 [preauth]",
        interpretation="Shows real-time SSH daemon authentication logs indicating brute-force attempts.",
        security_relevance="Fundamental for SOC triage, investigating unauthorized access attempts, and audit trails.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["system logs", "auth logs", "sshd logs", "audit logs"],
    ),
    "dmesg": CommandEntry(
        name="dmesg",
        category="system_logs",
        description="Print and control the kernel ring buffer.",
        syntax="dmesg [options]",
        example="dmesg -T | grep -i 'segfault\\|promiscuous'",
        expected_output="[Fri Aug 17 11:20:01 2026] eth0: entered promiscuous mode",
        interpretation="Shows kernel ring buffer events such as network interfaces entering promiscuous mode (packet sniffing).",
        security_relevance="Detects rootkit activity, hardware faults, memory segfaults (exploitation attempts), and unauthorized packet capture.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["kernel logs", "ring buffer", "kernel ring"],
    ),
    "grep": CommandEntry(
        name="grep",
        category="file_inspection",
        description="Search text files for lines matching regular expressions and strings.",
        syntax="grep [options] 'pattern' [file]",
        example="grep -rn 'Failed password' /var/log/auth.log | tail -n 5",
        expected_output="/var/log/auth.log:1284:Aug 17 10:00:01 host sshd[412]: Failed password for root from 10.0.0.5",
        interpretation="Extracts matching lines with line numbers from authentication logs.",
        security_relevance="Core tool for log triage, signature matching, and forensic timeline reconstruction.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["search logs", "find text", "filter"],
    ),
    "sha256sum": CommandEntry(
        name="sha256sum",
        category="crypto_hash",
        description="Compute and check SHA256 cryptographic hashes of files.",
        syntax="sha256sum [file]",
        example="sha256sum suspicious_binary.elf",
        expected_output="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  suspicious_binary.elf",
        interpretation="Outputs 64-character hexadecimal SHA-256 digest of the specified file.",
        security_relevance="Essential for verifying file integrity, checking binaries against Threat Intelligence / VirusTotal hashes.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["file hash", "checksum", "sha256", "integrity"],
    ),
    "tcpdump": CommandEntry(
        name="tcpdump",
        category="network",
        description="Command-line packet analyzer and network traffic sniffer.",
        syntax="tcpdump [options] [filter]",
        example="sudo tcpdump -nn -i any port 53 -c 10",
        expected_output="12:00:01.123456 IP 192.168.1.10.53412 > 8.8.8.8.53: 12345+ A? evil-domain.com. (33)",
        interpretation="Captures 10 DNS queries without resolving hostnames (-nn), showing DNS lookups to 8.8.8.8.",
        security_relevance="Captures suspicious network traffic, C2 beacons, DNS tunneling, and data exfiltration in real-time.",
        risk_level="REQUIRES_AUTHORIZATION",
        authorization_required=True,
        aliases=["packet capture", "sniff traffic", "pcap", "network capture"],
    ),
    "nmap": CommandEntry(
        name="nmap",
        category="recon",
        description="Network exploration tool and security / port scanner.",
        syntax="nmap [options] [target]",
        example="nmap -sV -sC -p 22,80,443 192.168.1.1",
        expected_output="PORT    STATE SERVICE VERSION\n22/tcp  open  ssh     OpenSSH 8.9p1 Ubuntu\n80/tcp  open  http    Apache httpd 2.4.52\n443/tcp open  ssl/ssl OpenSSL 3.0.2",
        interpretation="Identifies open ports, running service banners, and default NSE script findings.",
        security_relevance="Used for attack surface discovery, network inventory, and auditing exposed services.",
        risk_level="REQUIRES_AUTHORIZATION",
        authorization_required=True,
        aliases=["port scan", "network scan", "reconnaissance", "service discovery"],
    ),
    "lsof": CommandEntry(
        name="lsof",
        category="process",
        description="List open files, network sockets, and associated processes.",
        syntax="lsof [options]",
        example="lsof -i :8000",
        expected_output="COMMAND   PID     USER   FD   TYPE DEVICE SIZE/OFF NODE NAME\npython3 14820 www-data    3u  IPv4  481920      0t0  TCP *:8000 (LISTEN)",
        interpretation="Identifies which exact process ID (14820) and user (www-data) has opened network port 8000.",
        security_relevance="Helps pinpoint rogue listening sockets and files held open by malicious processes.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["list open files", "who is using port", "port owner"],
    ),
    "iptables": CommandEntry(
        name="iptables",
        category="firewall",
        description="Administration tool for IPv4 packet filtering and NAT rules.",
        syntax="iptables [options]",
        example="sudo iptables -L -v -n --line-numbers",
        expected_output="Chain INPUT (policy DROP 12 packets, 720 bytes)\nnum   pkts bytes target     prot opt in     out     source               destination\n1     1204 98200 ACCEPT     all  --  lo     *       0.0.0.0/0            0.0.0.0/0",
        interpretation="Lists active packet filtering rules with packet counters and rule numbers.",
        security_relevance="Core Linux host-based firewall for dropping malicious IPs and restricting lateral movement.",
        risk_level="CAUTION",
        authorization_required=False,
        aliases=["firewall", "packet filter", "block ip", "firewall rules"],
    ),
    "openssl": CommandEntry(
        name="openssl",
        category="crypto_hash",
        description="Cryptography toolkit for TLS certificates, encryption, and hashing.",
        syntax="openssl [command] [options]",
        example="openssl s_client -connect example.com:443 -servername example.com",
        expected_output="CONNECTED(00000003)\n---\nCertificate chain\n 0 s:CN = example.com\n   i:C = US, O = Let's Encrypt, CN = R3\n---",
        interpretation="Inspects remote TLS certificate chain, expiration date, and cipher suites.",
        security_relevance="Validates TLS certificate validity, detects man-in-the-middle certificates, and tests cipher suites.",
        risk_level="SAFE",
        authorization_required=False,
        aliases=["tls check", "ssl certificate", "cert inspection"],
    ),
}
