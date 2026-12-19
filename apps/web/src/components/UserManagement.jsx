import { useEffect, useState } from "react";
import {
    createOrganisationUser,
    getOrganisationUsers,
    updateOrganisationUserRole,
    deleteOrganisationUser,
} from "../services/admin";

export default function UserManagement() {
  const [users, setUsers] = useState([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const [form, setForm] = useState({
    email: "",
    full_name: "",
    password: "",
    role: "member",
  });

  async function loadUsers() {
    try {
      setError("");
      const data = await getOrganisationUsers();
      setUsers(data);
    } catch (err) {
      setError(err.message || "Failed to load users");
    }
  }

  useEffect(() => {
    loadUsers();
  }, []);

  async function handleCreateUser(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    setMessage("");

    try {
      await createOrganisationUser(form);

      setMessage("User created successfully.");
      setForm({
        email: "",
        full_name: "",
        password: "",
        role: "member",
      });

      await loadUsers();
    } catch (err) {
      setError(err.message || "Failed to create user");
    } finally {
      setLoading(false);
    }
  }
    async function handleDeleteUser(userId) {
        const confirmed = window.confirm("Are you sure you want to delete this user?");

        if (!confirmed) return;

        try {
            setError("");
            setMessage("");

            await deleteOrganisationUser(userId);

            setMessage("User deleted successfully.");
            await loadUsers();
        } catch (err) {
            setError(err.message || "Failed to delete user");
        }
    }
  async function handleRoleChange(userId, role) {
    try {
      setError("");
      setMessage("");

      await updateOrganisationUserRole(userId, role);

      setMessage("User role updated successfully.");
      await loadUsers();
    } catch (err) {
      setError(err.message || "Failed to update role");
    }
  }

  return (
    <div className="mb-6 rounded-3xl border border-white/10 bg-white/[0.04] p-6">
      <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-indigo-300">
        Admin
      </div>

      <h2 className="text-xl font-semibold text-white">
        User Management
      </h2>

      {error && (
        <div className="mt-4 rounded-2xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-300">
          {error}
        </div>
      )}

      {message && (
        <div className="mt-4 rounded-2xl border border-emerald-500/20 bg-emerald-500/10 p-4 text-sm text-emerald-300">
          {message}
        </div>
      )}

      <form onSubmit={handleCreateUser} className="mt-6 grid gap-3 md:grid-cols-5">
        <input
          placeholder="Full name"
          value={form.full_name}
          onChange={(e) => setForm({ ...form, full_name: e.target.value })}
          className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none"
          required
        />

        <input
          type="email"
          placeholder="Email"
          value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })}
          className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none"
          required
        />

        <input
          type="password"
          placeholder="Password"
          value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })}
          className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none"
          required
        />

        <select
          value={form.role}
          onChange={(e) => setForm({ ...form, role: e.target.value })}
          className="rounded-2xl border border-white/10 bg-white/5 px-4 py-3 text-sm text-white outline-none"
        >
          <option value="member" className="bg-slate-900">
            member
          </option>
          <option value="viewer" className="bg-slate-900">
            viewer
          </option>
          <option value="admin" className="bg-slate-900">
            admin
          </option>
        </select>

        <button
          type="submit"
          disabled={loading}
          className="rounded-2xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
        >
          {loading ? "Creating..." : "Create user"}
        </button>
      </form>

      <div className="mt-6 space-y-2">
        {users.map((user) => (
          <div
            key={user.id}
            className="flex items-center justify-between gap-4 rounded-2xl border border-white/10 bg-white/5 p-4 text-sm"
          >
            <div>
              <div className="font-semibold text-white">
                {user.full_name}
              </div>
              <div className="text-slate-400">
                {user.email}
              </div>
            </div>
                <div className="flex items-center gap-2">
                    <select
                        value={user.role}
                        onChange={(e) => handleRoleChange(user.id, e.target.value)}
                        className="rounded-xl border border-white/10 bg-slate-900 px-3 py-2 text-sm text-white"
                    >
                        <option value="admin">admin</option>
                        <option value="member">member</option>
                        <option value="viewer">viewer</option>
                    </select>

                    <button
                        type="button"
                        onClick={() => handleDeleteUser(user.id)}
                        className="rounded-xl border border-red-500/20 bg-red-500/10 px-3 py-2 text-sm text-red-300 hover:bg-red-500/20"
                    >
                        Delete
                    </button>
                </div>
                </div>
        ))}
      </div>
    </div>
  );
}