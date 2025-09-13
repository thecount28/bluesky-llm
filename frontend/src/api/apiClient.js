import axios from "axios";
const API_BASE = "http://localhost:5000/api";

export async function fetchProfile(handle){
  const res = await axios.post(`${API_BASE}/fetch_profile`, { handle });
  return res.data;
}

export async function sendChat(session_id, message){
  const res = await axios.post(`${API_BASE}/chat`, { session_id, message });
  return res.data;
}
