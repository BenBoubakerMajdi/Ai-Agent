export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const API_ENDPOINT = {
  chatStream: "/api/chat/stream",
  conversation: (id: string) => `/api/conversation/${id}`,
} as const;
