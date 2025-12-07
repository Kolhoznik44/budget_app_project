
import React, { useEffect, useState } from 'react';
import api from '../utils/api';

const ObligatoryPaymentsPage = () => {
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [name, setName] = useState('');
  const [amount, setAmount] = useState('');
  const [dueDayOfMonth, setDueDayOfMonth] = useState('');
  const [formError, setFormError] = useState('');
  const [formSuccess, setFormSuccess] = useState('');

  const [editingPaymentId, setEditingPaymentId] = useState(null);

  const fetchPayments = async () => {
    try {
      const response = await api.get('obligatory-payments/');
      setPayments(response.data);
    } catch (err) {
      console.error('Ошибка при получении обязательных платежей:', err);
      setError('Не удалось загрузить обязательные платежи.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPayments();
  }, []);

  const handleAddOrUpdatePayment = async (e) => {
    e.preventDefault();
    setFormError('');
    setFormSuccess('');

    if (!name || !amount || !dueDayOfMonth) {
      setFormError('Все поля обязательны.');
      return;
    }
    if (isNaN(parseFloat(amount)) || parseFloat(amount) <= 0) {
      setFormError('Сумма должна быть положительным числом.');
      return;
    }
    if (isNaN(parseInt(dueDayOfMonth)) || parseInt(dueDayOfMonth) < 1 || parseInt(dueDayOfMonth) > 31) {
      setFormError('День месяца должен быть числом от 1 до 31.');
      return;
    }

    const payload = {
      name,
      amount: parseFloat(amount),
      due_day_of_month: parseInt(dueDayOfMonth),
    };

    try {
      if (editingPaymentId) {
        await api.put(`obligatory-payments/${editingPaymentId}/`, payload);
        setFormSuccess('Платеж успешно обновлен!');
      } else {
        await api.post('obligatory-payments/', payload);
        setFormSuccess('Платеж успешно добавлен!');
      }
      resetForm();
      fetchPayments(); // Обновить список платежей
    } catch (err) {
      console.error('Ошибка при сохранении платежа:', err.response?.data || err.message);
      setFormError('Не удалось сохранить платеж. Проверьте данные.');
    }
  };

  const handleEditClick = (payment) => {
    setEditingPaymentId(payment.id);
    setName(payment.name);
    setAmount(payment.amount);
    setDueDayOfMonth(payment.due_day_of_month);
    setFormError('');
    setFormSuccess('');
  };

  const handleDeleteClick = async (id) => {
    if (window.confirm('Вы уверены, что хотите удалить этот платеж?')) {
      try {
        await api.delete(`obligatory-payments/${id}/`);
        setFormSuccess('Платеж успешно удален!');
        fetchPayments();
      } catch (err) {
        console.error('Ошибка при удалении платежа:', err.response?.data || err.message);
        setFormError('Не удалось удалить платеж.');
      }
    }
  };

  const resetForm = () => {
    setName('');
    setAmount('');
    setDueDayOfMonth('');
    setEditingPaymentId(null);
    setFormError('');
    setFormSuccess('');
  };

  if (loading) return <div className="container">Загрузка обязательных платежей...</div>;
  if (error) return <div className="container error-message">{error}</div>;

  return (
    <div className="container">
      <h1>Обязательные Ежемесячные Платежи</h1>

      <div className="form-card">
        <h2>{editingPaymentId ? 'Редактировать Платеж' : 'Добавить Новый Платеж'}</h2>
        {formSuccess && <p style={{ color: 'var(--accent-color)' }}>{formSuccess}</p>}
        {formError && <p className="error-message">{formError}</p>}
        <form onSubmit={handleAddOrUpdatePayment}>
          <div className="form-group">
            <label htmlFor="name">Название платежа:</label>
            <input
              type="text"
              id="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          </div>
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
            <label htmlFor="dueDayOfMonth">День месяца (1-31):</label>
            <input
              type="number"
              id="dueDayOfMonth"
              value={dueDayOfMonth}
              onChange={(e) => setDueDayOfMonth(e.target.value)}
              required
              min="1"
              max="31"
            />
          </div>
          <div className="flex-row gap-md">
            <button type="submit" className="btn btn-primary">
              {editingPaymentId ? 'Обновить Платеж' : 'Добавить Платеж'}
            </button>
            {editingPaymentId && (
              <button type="button" onClick={resetForm} className="btn btn-outline">
                Отмена
              </button>
            )}
          </div>
        </form>
      </div>

      <div className="card" style={{ marginTop: '40px' }}>
        <div className="card-header">
          <h3>Все Обязательные Платежи</h3>
        </div>
        {payments.length > 0 ? (
          <ul className="list-unstyled">
            {payments.map((payment) => (
              <li key={payment.id} className="list-item">
                <div>
                  <strong>{payment.name}</strong>
                  <br />
                  <small>До {payment.due_day_of_month} числа</small>
                </div>
                <div className="flex-row gap-md">
                  <span className="expense-amount">-{payment.amount} ₽</span>
                  <button onClick={() => handleEditClick(payment)} className="btn btn-primary">
                    Редактировать
                  </button>
                  <button onClick={() => handleDeleteClick(payment.id)} className="btn btn-danger">
                    Удалить
                  </button>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <p>Пока нет обязательных платежей. Добавьте первый!</p>
        )}
      </div>
    </div>
  );
};

export default ObligatoryPaymentsPage;