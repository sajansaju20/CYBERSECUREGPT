import { BlindSpotData, AutoPatchData } from '@/types/chat';

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL !== undefined
    ? process.env.NEXT_PUBLIC_API_URL.replace(/\/$/, '')
    : (typeof window !== 'undefined' ? '' : 'http://127.0.0.1:8000');

export interface ChatApiRequest {
  message: string;
  conversation_id?: string;
  system_prompt?: string;
  temperature?: number;
  module?: string;
}

export interface ChatApiResponse {
  success: boolean;
  response: string;
  provider?: string;
  model?: string;
  timestamp?: string;
  conversation_id?: string;
  intent?: string;
  agent?: string;
}

export interface HealthApiResponse {
  success: boolean;
  status: string;
  provider?: string;
  model?: string;
  ollama_url?: string;
  model_available?: boolean;
  available_models?: string[];
  error_code?: string;
}

export class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  /**
   * Health Check: Validates connection to FastAPI backend and Ollama.
   */
  async checkHealth(): Promise<HealthApiResponse> {
    try {
      const res = await fetch(`${this.baseUrl}/api/chat/health`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        cache: 'no-store',
      });
      if (!res.ok) {
        return {
          success: false,
          status: 'offline',
          error_code: `HTTP_${res.status}`,
        };
      }
      return await res.json();
    } catch {
      return {
        success: false,
        status: 'offline',
        error_code: 'CONNECTION_FAILED',
      };
    }
  }

  /**
   * Non-Streaming Chat Completion
   */
  async sendMessage(request: ChatApiRequest): Promise<ChatApiResponse> {
    const res = await fetch(`${this.baseUrl}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: request.message,
        conversation_id: request.conversation_id,
        system_prompt: request.system_prompt,
        temperature: request.temperature ?? 0.7,
        module: request.module,
      }),
    });

    if (!res.ok) {
      let errDetail = 'Chat API request failed';
      try {
        const errorJson = await res.json();
        errDetail = errorJson.detail || errorJson.message || errDetail;
      } catch {
        // Use default fallback
      }
      throw new Error(`[${res.status}] ${errDetail}`);
    }

    return await res.json();
  }

  /**
   * Streaming Chat via Server-Sent Events (SSE)
   */
  async streamChat(
    request: ChatApiRequest,
    callbacks: {
      onChunk: (delta: string) => void;
      onCursor?: (state: string) => void;
      onDone: (fullText: string) => void;
      onError?: (err: Error) => void;
    },
    signal?: AbortSignal
  ): Promise<void> {
    let accumulatedText = '';
    let streamHasError = false;

    try {
      const res = await fetch(`${this.baseUrl}/api/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Accept: 'text/event-stream',
        },
        body: JSON.stringify({
          message: request.message,
          conversation_id: request.conversation_id,
          system_prompt: request.system_prompt,
          temperature: request.temperature ?? 0.7,
          module: request.module,
        }),
        signal,
      });

      if (!res.ok) {
        let errMessage = 'Chat stream request failed';
        try {
          const errData = await res.json();
          errMessage = errData.detail || errData.message || errMessage;
        } catch {
          // Keep default message
        }
        const httpError = new Error(`[${res.status}] ${errMessage}`);
        callbacks.onError?.(httpError);
        throw httpError;
      }

      if (!res.body) {
        throw new Error('ReadableStream not supported in this browser environment.');
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split(/\r?\n/);
        buffer = lines.pop() || '';

        for (const line of lines) {
          const trimmed = line.trim();
          if (!trimmed || !trimmed.startsWith('data:')) continue;

          const jsonString = trimmed.replace(/^data:\s*/, '');
          if (!jsonString) continue;

          let event: Record<string, unknown>;
          try {
            event = JSON.parse(jsonString);
          } catch (jsonErr) {
            console.warn('Failed to parse SSE JSON payload:', jsonString, jsonErr);
            continue;
          }

          if (event.type === 'start') {
            // Stream initialized
          } else if (event.type === 'cursor' && typeof event.state === 'string') {
            callbacks.onCursor?.(event.state);
          } else if (event.type === 'chunk' && typeof event.delta === 'string') {
            accumulatedText += event.delta;
            callbacks.onChunk(event.delta);
          } else if (event.type === 'done') {
            const finalText = typeof event.text === 'string' ? event.text : accumulatedText;
            callbacks.onDone(finalText);
          } else if (event.type === 'fallback') {
            const fallbackText = typeof event.text === 'string' ? event.text : '';
            if (fallbackText && !accumulatedText) {
              accumulatedText = fallbackText;
              callbacks.onChunk(fallbackText);
            }
            callbacks.onDone(accumulatedText);
          } else if (event.type === 'error') {
            streamHasError = true;
            const errorMsg =
              (typeof event.message === 'string' && event.message) ||
              (typeof event.error === 'string' && event.error) ||
              'Local AI model is currently unavailable.';
            callbacks.onCursor?.('done');
            if (callbacks.onError) {
              callbacks.onError(new Error(errorMsg));
            }
            return;
          }
        }
      }

      if (!streamHasError) {
        callbacks.onDone(accumulatedText);
        callbacks.onCursor?.('done');
      }
    } catch (err: unknown) {
      if (signal?.aborted) {
        callbacks.onCursor?.('done');
        return;
      }
      callbacks.onCursor?.('done');
      const errorObj = err instanceof Error ? err : new Error(String(err));
      if (callbacks.onError) {
        callbacks.onError(errorObj);
      } else {
        throw errorObj;
      }
    }
  }

  /**
   * Specialized Vision / Document Analysis
   */
  async analyzeVision(prompt: string, file: File): Promise<{ response: string }> {
    try {
      const formData = new FormData();
      formData.append('prompt', prompt);
      formData.append('file', file);

      const res = await fetch(`${this.baseUrl}/api/cyber/vision`, {
        method: 'POST',
        body: formData,
      });
      if (res.ok) {
        return await res.json();
      }
    } catch {
      // Fall through to fallback
    }

    // Fallback: send as structured text message with attachment note
    const chatRes = await this.sendMessage({
      message: `${prompt}\n\n[Attached File: ${file.name} (${(file.size / 1024).toFixed(1)} KB)]`,
    });
    return { response: chatRes.response };
  }

  /**
   * Specialized Blind Spot Analyzer
   */
  async analyzeBlindSpot(logData: string): Promise<BlindSpotData> {
    const res = await fetch(`${this.baseUrl}/api/cyber/blindspot`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ log_data: logData }),
    });
    if (!res.ok) throw new Error('Blind spot analysis failed');
    return await res.json();
  }

  /**
   * Specialized SOC Auto-Patch
   */
  async generatePatch(vulnDescription: string, codeSnippet?: string): Promise<AutoPatchData> {
    const res = await fetch(`${this.baseUrl}/api/cyber/autopatch`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        vulnerability: vulnDescription,
        code_snippet: codeSnippet,
      }),
    });
    if (!res.ok) throw new Error('Auto-patch generation failed');
    return await res.json();
  }

  /**
   * Specialized SOC Auto-Patch alias for ChatContainer
   */
  async analyzeAutoPatch(vulnDescription: string, codeSnippet?: string): Promise<AutoPatchData> {
    return this.generatePatch(vulnDescription, codeSnippet);
  }
}

export const api = new ApiClient();
