import { QueryClient } from "@tanstack/react-query";

/**
 * Shared QueryClient instance — ADR-006.
 * staleTime: 60s, gcTime: 5min.
 */
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 60_000,
      gcTime: 300_000,
      refetchOnWindowFocus: true,
      retry: 1,
    },
  },
});
