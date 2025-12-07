//"AddExpensePage"
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../utils/api';

const AddExpensePage = () => {
  const [amount, setAmount] = useState('');
  const [description, setDescription] = useState('');
  const [date, setDate] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');
    try {
      await api.post('expenses/', {
        amount: parseFloat(amount),
        description,
        date,
      });
      setSuccess('Расход успешно добавлен!');
      setAmount('');
      setDescription('');
      setDate('');
      navigate('/dashboard'); 
    } catch (err) {
      console.error('Ошибка при добавлении расхода:', err.response?.data || err.message);
      setError('Не удалось добавить расход. Проверьте данные.');
    }
  };

  return (
    <div className="form-card">
      <h1>Добавить Расход</h1>
      {success && <p style={{ color: 'var(--accent-color)' }}>{success}</p>}
      {error && <p className="error-message">{error}</p>}
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="amount">Сумма:</label>
          <input
            type="number"
            id="amount"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            required
            step="0.01"
            min="0"
          />
        </div>
        <div className="form-group">
          <label htmlFor="description">Описание:</label>
          <input
            type="text"
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
          />
        </div>
        <div className="form-group">
          <label htmlFor="date">Дата:</label>
          <input
            type="date"
            id="date"
            value={date}
            onChange={(e) => setDate(e.target.value)}
            required
          />
        </div>
        <button type="submit" className="btn btn-danger">Добавить Расход</button>
      </form>
    </div>
  );
};

export default AddExpensePage;