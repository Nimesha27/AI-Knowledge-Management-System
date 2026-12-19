const API_URL = "http://127.0.0.1:8000";

function authHeaders() {
    const token = localStorage.getItem("access_token");

    return {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
    };
}

export async function getOrganisationUsers() {
    const res = await fetch(`${API_URL}/organisation/users`, {
        headers: authHeaders(),
    });

    const data = await res.json();

    if (!res.ok) {
        throw new Error(data.detail || "Failed to load users");
    }

    return data.users || [];
}

export async function createOrganisationUser(payload) {
    const res = await fetch(`${API_URL}/organisation/users/create`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify(payload),
    });

    const data = await res.json();

    if (!res.ok) {
        throw new Error(data.detail || "Failed to create user");
    }

    return data;
}

export async function updateOrganisationUserRole(userId, role) {
    const res = await fetch(`${API_URL}/organisation/users/${userId}/role`, {
        method: "PATCH",
        headers: authHeaders(),
        body: JSON.stringify({ role }),
    });

    const data = await res.json();

    if (!res.ok) {
        throw new Error(data.detail || "Failed to update role");
    }

    return data;
}

export async function deleteOrganisationUser(userId) {
    const res = await fetch(`${API_URL}/organisation/users/${userId}`, {
        method: "DELETE",
        headers: authHeaders(),
    });

    const data = await res.json();

    if (!res.ok) {
        throw new Error(data.detail || "Failed to delete user");
    }

    return data;
}