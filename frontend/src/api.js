import { message } from "antd";

const API_URL = "http://localhost:8000";

// Calls the backend. Sends the login token if there is one and shows errors as a popup.
export async function api(path, method = "GET", body = null) {
  const headers = { "Content-Type": "application/json" };
  const token = localStorage.getItem("token");
  if (token) headers.Authorization = "Bearer " + token;

  const res = await fetch(API_URL + path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null,
  });
  const data = await res.json();
  if (!res.ok) {
    message.error(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail));
    throw new Error("Request failed: " + path);
  }
  return data;
}

// The logged-in user is kept in localStorage
export function currentUser() {
  return JSON.parse(localStorage.getItem("user"));
}
