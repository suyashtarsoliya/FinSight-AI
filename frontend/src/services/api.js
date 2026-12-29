import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
  timeout: 15000,
});

export const getStocks = async (search = "") => {
  const response = await api.get("/api/stocks/", {
    params: { search, limit: 20 },
  });

  return response.data;
};

export const getHealth = async () => {
  const response = await api.get("/api/health");
  return response.data;
};

export default api;