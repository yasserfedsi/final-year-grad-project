// static/JS/config/firebase.config.js
export async function loadFirebaseConfig() {
  const response = await fetch("/firebase-config");
  if (!response.ok) {
    throw new Error("Failed to load Firebase config");
  }
  return await response.json();
}
