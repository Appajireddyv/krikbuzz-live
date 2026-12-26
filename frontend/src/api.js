export async function api(path, body, token) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(path, {
    method: body ? "POST" : "GET",
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const data = await res.json().catch(() => ({}));
    if (res.status === 401 && token) {
    localStorage.removeItem("session");
    location.reload();
  }

  if (!res.ok) {
    const message = data.detail || Object.values(data).flat().join(" ");
    throw new Error(message || "Something went wrong. Try again.");
  }
  return data;
}