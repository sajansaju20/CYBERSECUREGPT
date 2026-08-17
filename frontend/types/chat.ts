export type ModuleType =
  | 'chat'
  | 'blindspot'
  | 'autopatch'
  | 'apk'
  | 'threatintel'
  | 'ctf';

export type RoleType = 'user' | 'assistant' | 'system';

export interface AttachmentFile {
  id: string;
  name: string;
  size: number;
  type: string;
  previewUrl?: string;
  file?: File;
}

export interface BlindSpotData {
  analysis: string;
  blind_spots_found: string[];
  next_command: string;
  severity?: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  evidence?: string;
  why_it_matters?: string;
}

export interface AutoPatchData {
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL' | 'UNKNOWN';
  vulnerability_name: string;
  explanation: string;
  patched_code: string;
  original_code?: string;
  cwe?: string;
}

export interface ApkAnalysisData {
  application_name: string;
  package_name?: string;
  risk_score: number; // 0 to 100
  verdict: 'SAFE' | 'SUSPICIOUS' | 'MALICIOUS';
  permissions: string[];
  suspicious_components: string[];
  ai_analysis: string;
}

export interface ThreatIntelData {
  ioc: string;
  ioc_type: 'IP' | 'DOMAIN' | 'HASH' | 'CVE' | 'URL';
  threat_level: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  mitre_technique?: string;
  mitre_id?: string;
  confidence_score: number; // 0 to 100
  source: string;
  summary: string;
  tags?: string[];
}

export interface CtfHintData {
  challenge_name?: string;
  category?: string;
  difficulty?: 'EASY' | 'MEDIUM' | 'HARD' | 'INSANE';
  hint_level: number;
  hint_text: string;
  suggested_tool?: string;
  next_step?: string;
}

export interface Message {
  id: string;
  role: RoleType;
  content: string;
  timestamp: string | Date;
  module?: ModuleType;
  attachments?: AttachmentFile[];
  isStreaming?: boolean;
  
  // Specialized structured security widgets
  isBlindSpotWidget?: boolean;
  blindSpotData?: BlindSpotData;

  isAutoPatchWidget?: boolean;
  autoPatchData?: AutoPatchData;

  isApkWidget?: boolean;
  apkData?: ApkAnalysisData;

  isThreatIntelWidget?: boolean;
  threatIntelData?: ThreatIntelData;

  isCtfWidget?: boolean;
  ctfData?: CtfHintData;

  error?: boolean;
  errorMessage?: string;
}

export interface Conversation {
  id: string;
  title: string;
  module: ModuleType;
  createdAt: string;
  updatedAt: string;
  messages: Message[];
  pinned?: boolean;
}

export interface SSEChunkEvent {
  type: 'chunk';
  conversation_id?: string;
  delta: string;
}

export interface SSEDoneEvent {
  type: 'done';
  conversation_id?: string;
  text: string;
}

export interface SSECursorEvent {
  type: 'cursor';
  state: 'typing' | 'done';
  conversation_id?: string;
}

export interface SSEFallbackEvent {
  type: 'fallback';
  conversation_id?: string;
  text: string;
  error?: string;
  mode?: string;
}

export interface SSEErrorEvent {
  type: 'error';
  conversation_id?: string;
  error: string;
}

export type SSEEvent =
  | SSEChunkEvent
  | SSEDoneEvent
  | SSECursorEvent
  | SSEFallbackEvent
  | SSEErrorEvent;

export interface ModuleConfig {
  id: ModuleType;
  name: string;
  tagline: string;
  shortDescription: string;
  placeholder: string;
  iconName: string;
  accentColor: string;
  initialPromptHint?: string;
  starterPrompts: string[];
}
