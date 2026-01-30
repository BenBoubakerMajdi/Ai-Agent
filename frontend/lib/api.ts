import { API_BASE_URL, API_ENDPOINT } from "./config";

export interface Message {
  role: "user" | "assistant";
  content: string;
}

export interface ChatRequest {
  message: string;
  conversation_id: string;
}

export interface ConversationResponse {
  messages: Message[];
}

class APIClient {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(
    endpoint: string,
    options?: RequestInit,
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;

    const response = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options?.headers,
      },
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }

    return response.json();
  }

  async StreamChat(
    request: ChatRequest,
    onChunk: (chunk: string) => void,
    onDone: () => void,
    onError: (error: string) => void,
  ): Promise<void> {
    try {
      const response = await fetch(
        `${this.baseUrl}${API_ENDPOINT.chatStream}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(request),
        },
      );

      if (!response.ok) {
        throw new Error(`Failed to fetch: ${response.statusText}`);
      }
      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error("No reader available");
      }

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split("\n");

        for (const line of lines) {
          if (line.startsWith("data: ")) {
            try {
              const data = JSON.parse(line.slice(6));
              if (data.error) {
                onError(data.content);
                return;
              }
              if (data.done) {
                onDone();
                return;
              }

              onChunk(data.content);
            } catch (e) {
              onError(e instanceof Error ? e.message : "An error occurred");
            }
          }
        }
      }
    } catch (error) {
      onError(error instanceof Error ? error.message : "An error occurred");
    }
  }

  //Get Conversation history
  async getConversation(conversationId: string): Promise<ConversationResponse> {
    return this.request<ConversationResponse>(
      API_ENDPOINT.conversation(conversationId),
    );
  }

  //Clear Conversation
  async ClearConversation(conversationId: string): Promise<{ status: string }> {
    return this.request<{ status: string }>(
      API_ENDPOINT.conversation(conversationId),
      { method: "DELETE" },
    );
  }
}

//Export singleton instance
export const apiClient = new APIClient(API_BASE_URL);
