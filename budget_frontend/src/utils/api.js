
import axios from 'axios';

// Базовый URL для нашего Django API
const API_BASE_URL = 'http://127.0.0.1:8000/api/';

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Добавляем перехватчик запросов, чтобы автоматически добавлять токен
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token'); // Получаем токен из локального хранилища
    if (token) {
      config.headers.Authorization = `Token ${token}`; // Добавляем токен в заголовок
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Добавляем перехватчик ответов для обработки ошибок аутентификации
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // Если токен недействителен или отсутствует, выходим из системы
      console.log("Токен недействителен или истек, выход из системы...");
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      // window.location.href = '/login'; // Можно перенаправлять на страницу входа
    }
    return Promise.reject(error);
  }
);

export default api;