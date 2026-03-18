import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../lib/api-client";

export interface User {
  id: number;
  username: string;
  role: string;
}

export function useUsers() {
  return useQuery({
    queryKey: ["admin", "users"],
    queryFn: async (): Promise<User[]> => {
      // Placeholder — the /api/auth/register is admin-only creation
      // For listing users we'd need a dedicated endpoint; return empty for now
      return [];
    },
  });
}

export function useRegisterUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (body: {
      username: string;
      password: string;
      role: string;
    }) => {
      const { data } = await apiClient.post("/auth/register", body);
      return data as User;
    },
    onSuccess: () =>
      queryClient.invalidateQueries({ queryKey: ["admin", "users"] }),
  });
}
