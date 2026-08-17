import { ModuleConfig, ModuleType } from '@/types/chat';

export const APP_NAME = 'CyberSecureGPT';
export const APP_TAGLINE = 'Learn. Investigate. Defend.';
export const APP_DESCRIPTION =
  'AI-native cybersecurity assistant for proactive threat investigation, vulnerability remediation, CTF coaching, and autonomous security defense.';

export const MODULES: Record<ModuleType, ModuleConfig> = {
  chat: {
    id: 'chat',
    name: 'Chat Operations',
    tagline: 'General Cyber Intelligence & Defense Assistant',
    shortDescription: 'Interactive cybersecurity conversational intelligence and tactical guidance.',
    placeholder: 'Ask CyberSecureGPT anything about cybersecurity, protocols, attacks, or defense...',
    iconName: 'MessageSquare',
    accentColor: '#A855F7', // Electric purple
    starterPrompts: [
      'Explain how Cross-Site Scripting (XSS) works with prevention code',
      'Analyze the difference between EDR and SIEM detection mechanics',
      'How to audit an AWS S3 bucket for accidental public exposure',
      'Explain the Kerberoasting active directory attack flow',
    ],
  },
  blindspot: {
    id: 'blindspot',
    name: 'Blind Spot Analyzer',
    tagline: 'SIEM & SOC Log Gap Detection Engine',
    shortDescription: 'Detect unmonitored attack paths, log telemetry blind spots, and missing detection rules.',
    placeholder: 'Paste SIEM logs, auth dumps, or describe your telemetry architecture...',
    iconName: 'EyeOff',
    accentColor: '#D946EF', // Fuchsia
    starterPrompts: [
      'Analyze these failed SSH auth logs for brute-force blind spots:\n"Failed password for invalid user admin from 192.168.1.100 port 44322 ssh2"',
      'Identify blind spots in our endpoint telemetry for PowerShell obfuscation',
      'Find gaps in DNS tunneling detection across internal recursive resolvers',
      'Evaluate log coverage for lateral movement via WMI execution',
    ],
  },
  autopatch: {
    id: 'autopatch',
    name: 'SOC Auto-Patcher',
    tagline: 'Automated Vulnerability Remediation & Code Hardening',
    shortDescription: 'Analyze vulnerable code snippets and generate hardened, production-ready secure patches.',
    placeholder: 'Paste vulnerable source code (Python, JS, Go, SQL, PHP, Java, C)...',
    iconName: 'Code2',
    accentColor: '#10B981', // Emerald green
    starterPrompts: [
      'Patch this vulnerable Python SQL query:\nquery = f"SELECT * FROM users WHERE user=\'{username}\' AND pass=\'{password}\'"',
      'Fix SSRF vulnerability in this Node.js fetch handler',
      'Harden this JWT verification snippet against algorithm confusion',
      'Remediate insecure deserialization in this Python pickle endpoint',
    ],
  },
  apk: {
    id: 'apk',
    name: 'APK Investigation',
    tagline: 'Mobile Malware & Static Security Analyzer',
    shortDescription: 'Inspect Android APK manifests, dangerous permissions, suspicious exports, and hidden C2 URLs.',
    placeholder: 'Upload an APK or describe package permissions and exported components...',
    iconName: 'PackageSearch',
    accentColor: '#06B6D4', // Cyan
    starterPrompts: [
      'Analyze an APK with RECEIVE_BOOT_COMPLETED and hidden accessibility services',
      'What are the security risks of android:exported="true" on sensitive ContentProviders?',
      'How to decompile and identify hardcoded API secrets using jadx or apktool',
      'Detect overlay attack mechanisms in malicious Android banking trojans',
    ],
  },
  threatintel: {
    id: 'threatintel',
    name: 'Threat Intelligence',
    tagline: 'IOC Enrichment, Threat Actor & CVE Profiler',
    shortDescription: 'Correlate IOCs, IP addresses, domains, file hashes, CVEs, and MITRE ATT&CK techniques.',
    placeholder: 'Enter an IOC, CVE (e.g. CVE-2024-3094), IP, domain, or SHA256 hash...',
    iconName: 'Radar',
    accentColor: '#3B82F6', // Blue
    starterPrompts: [
      'Lookup threat intelligence for CVE-2024-3094 (XZ Utils backdoor)',
      'Analyze IOC IP 185.220.101.5 for known malicious infrastructure',
      'Explain MITRE ATT&CK T1059.001 (PowerShell Execution) and detection signatures',
      'Correlate indicators for Lazarus Group financial cyber espionage campaigns',
    ],
  },
  ctf: {
    id: 'ctf',
    name: 'CTF Challenges',
    tagline: 'Socratic Cybersecurity Mentor & Exploit Guide',
    shortDescription: 'Step-by-step CTF hints, binary exploitation guidance, crypto breakdowns, and web exploitation tips.',
    placeholder: 'Describe the CTF challenge, category (Web/Pwn/Crypto/Forensics), or paste decompiled code...',
    iconName: 'Flag',
    accentColor: '#F59E0B', // Amber
    starterPrompts: [
      'Give me a step-by-step hint for a blind SQL injection CTF challenge without spoiling the flag',
      'How do I calculate buffer overflow RIP offset with gdb and pwntools cyclic pattern?',
      'Guide me through RSA with small exponent e=3 without giving away the direct solution',
      'How to extract hidden LSB steganography data from an anomalous PNG file',
    ],
  },
};

export const QUICK_ACTIONS = [
  {
    id: 'threat',
    label: 'Analyze a Threat',
    module: 'threatintel' as ModuleType,
    prompt: 'Analyze current active threat intelligence on ransomware deployment techniques.',
    icon: 'Radar',
  },
  {
    id: 'vuln',
    label: 'Explain a Vulnerability',
    module: 'chat' as ModuleType,
    prompt: 'Explain Server-Side Request Forgery (SSRF) vulnerabilities and modern mitigations.',
    icon: 'ShieldAlert',
  },
  {
    id: 'logs',
    label: 'Analyze Security Logs',
    module: 'blindspot' as ModuleType,
    prompt: 'Analyze these authentication logs for suspicious anomalies and blind spots.',
    icon: 'EyeOff',
  },
  {
    id: 'ctf-practice',
    label: 'Practice a CTF',
    module: 'ctf' as ModuleType,
    prompt: 'I need a practice challenge on Web Security: JWT bypass with None algorithm.',
    icon: 'Flag',
  },
  {
    id: 'apk-inspect',
    label: 'Investigate an APK',
    module: 'apk' as ModuleType,
    prompt: 'How do I statically analyze an Android APK for insecure broadcast receivers and exported activities?',
    icon: 'PackageSearch',
  },
];

export const RECENT_CONVERSATIONS_KEY = 'cybersecuregpt_conversations';
export const ACTIVE_CONVERSATION_ID_KEY = 'cybersecuregpt_active_id';
export const USER_SETTINGS_KEY = 'cybersecuregpt_settings';
