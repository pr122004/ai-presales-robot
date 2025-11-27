import axios from "axios";

// adjust to your backend IP/port
export const api = axios.create({
  baseURL: "http://localhost:8000",
});
