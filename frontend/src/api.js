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
  // We sent a token but the backend no longer knows it (expired, or deleted by seed_demo.py):
  // forget the old login and go to the login page. /login itself answers 401 for a wrong password.
  if (res.status === 401 && token && path !== "/login") {
    localStorage.clear();
    window.location.href = "/login?expired=1";
    throw new Error("Session expired");
  }
  const data = await res.json();
  if (!res.ok) {
    message.error(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail));
    throw new Error("Request failed: " + path);
  }
  return data;
}

// Sends a file as multipart form data (the JSON helper above can't send files)
export async function upload(path, file) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(API_URL + path, {
    method: "POST",
    headers: { Authorization: "Bearer " + localStorage.getItem("token") },
    body: form,
  });
  const data = await res.json();
  if (!res.ok) {
    message.error(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail));
    throw new Error("Upload failed: " + path);
  }
  return data;
}

// Images are served by the backend from MongoDB GridFS
export function imageUrl(imageId) {
  return API_URL + "/images/" + imageId;
}

// The logged-in user is kept in localStorage
export function currentUser() {
  return JSON.parse(localStorage.getItem("user"));
}
