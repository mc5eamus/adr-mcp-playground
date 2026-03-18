import { useState } from "react";
import { useRegisterUser } from "../../api/admin";

export function UserManagement() {
  const registerUser = useRegisterUser();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("operator");
  const [message, setMessage] = useState("");

  const handleRegister = (e: React.FormEvent) => {
    e.preventDefault();
    registerUser.mutate(
      { username, password, role },
      {
        onSuccess: (user) => {
          setMessage(`User "${user.username}" created with role "${user.role}"`);
          setUsername("");
          setPassword("");
        },
        onError: () => setMessage("Failed to create user"),
      },
    );
  };

  return (
    <div className="space-y-4">
      <h3 className="text-sm font-semibold text-gray-700">Register User</h3>
      <form onSubmit={handleRegister} className="space-y-3">
        <div className="grid grid-cols-3 gap-3">
          <input
            type="text"
            required
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className="rounded border border-gray-300 px-3 py-2 text-sm"
          />
          <input
            type="password"
            required
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="rounded border border-gray-300 px-3 py-2 text-sm"
          />
          <select
            value={role}
            onChange={(e) => setRole(e.target.value)}
            className="rounded border border-gray-300 px-3 py-2 text-sm"
          >
            <option value="operator">Operator</option>
            <option value="supervisor">Supervisor</option>
            <option value="admin">Admin</option>
          </select>
        </div>
        <button
          type="submit"
          disabled={registerUser.isPending}
          className="rounded bg-lab-600 px-4 py-2 text-sm text-white hover:bg-lab-700 disabled:opacity-50"
        >
          Create User
        </button>
      </form>
      {message && <p className="text-sm text-green-600">{message}</p>}
    </div>
  );
}
