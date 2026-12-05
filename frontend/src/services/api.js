import axios from 'axios';
export const api=axios.create({baseURL:import.meta.env.VITE_API_URL||'http://localhost:8000',timeout:15000});
export async function request(path,{token,method='get',data}={}){const response=await api({url:path,method,data,headers:token?{Authorization:`Bearer ${token}`}:{}});return response.data;}
