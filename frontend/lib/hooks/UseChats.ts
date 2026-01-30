import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../api";

export const chatKeys = {
  all: ["chat"] as const,
  conversation: (id: string) => [...chatKeys.all, "conversation", id] as const,
};

//? ======================= HOOKS =======================

//! Stream chat (Custom hook for streaming)
//? This hook provides a function to stream messages with React Query integration
export function useStreamChat() {
  const queryClient = useQueryClient();

  return {
    streamMessage: async (
      message: string, // User's message to send
      conversationId: string,
      callbacks: {
        // Object containing callback functions
        onChunk: (chunk: string) => void;
        onDone: () => void;
        onError: (error: string) => void;
      },
    ) => {
      await apiClient.StreamChat(
        { message, conversation_id: conversationId },
        callbacks.onChunk,
        () => {
          // Invalidate conversation cache when done
          queryClient.invalidateQueries({
            queryKey: chatKeys.conversation(conversationId),
          });
          callbacks.onDone();
        },
        callbacks.onError,
      );
    },
  };
}

//! Get conversation history
export function useConversation(conversationId: string) {
  return useQuery({
    queryKey: chatKeys.conversation(conversationId),
    queryFn: () => apiClient.getConversation(conversationId),
    //No refresh
    refetchOnMount: false,
    refetchOnWindowFocus: false,
  });
}

//! Clear conversation
export function useClearConversation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (conversationId: string) =>
      apiClient.ClearConversation(conversationId),

    onSuccess: (_, conversationId) => {
      // Invalidate and refetch conversation
      queryClient.invalidateQueries({
        queryKey: chatKeys.conversation(conversationId),
      });
    },
  });
}
