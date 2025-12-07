
import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import TransactionList from '../components/TransactionList';
import { Link } from 'react-router-dom';

const DashboardPage = () => {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const response = await api.get('budget-summary/');
        setSummary(response.data);
      } catch (err) {
        console.error('Ошибка при получении сводки бюджета:', err);
        setError('Не удалось загрузить данные бюджета. Попробуйте снова.');
      } finally {
        setLoading(false);
      }
    };
    fetchSummary();
  }, []);

  if (loading) return <div className="container">Загрузка данных бюджета...</div>;
  if (error) return <div className="container error-message">{error}</div>;
  if (!summary) return <div className="container">Нет данных для отображения.</div>;

  return (
    <div className="container">
      <h1>Обзор Бюджета на Текущий Месяц</h1>

      <div className="dashboard-grid">
        <div className="dashboard-summary-card balance">
          <h2>Текущий Баланс (месяц)</h2>
          <p>{summary.current_balance_this_month.toFixed(2)} ₽</p>
          
        </div>
        <div className="dashboard-summary-card income">
          <h2>Доходы за Месяц</h2>
          <p>{summary.monthly_income.toFixed(2)} ₽</p>
        </div>
        <div className="dashboard-summary-card expense">
          <h2>Расходы за Месяц</h2>
          <p>{summary.monthly_expense.toFixed(2)} ₽</p>
        </div>
        <div className="dashboard-summary-card obligatory">
          <h2>Обязательные Платежи</h2>
          <p>{summary.total_obligatory_payments_this_month.toFixed(2)} ₽</p>
        </div>
      </div>

      <div className="dashboard-grid" style={{ marginTop: '40px' }}>
        <TransactionList title="Последние Транзакции" transactions={summary.recent_transactions} />

        <div className="card">
          <div className="card-header">
            <h3>Обязательные Платежи</h3>
            <Link to="/obligatory-payments" className="btn btn-outline">Все платежи</Link>
          </div>
          <ul className="list-unstyled">
            {summary.obligatory_payments_list.length > 0 ? (
              summary.obligatory_payments_list.map((payment) => (
                <li key={payment.id} className="list-item">
                  <div>
                    <strong>{payment.name}</strong>
                    <br />
                    <small>До {payment.due_day_of_month} числа</small>
                  </div>
                  <span className="expense-amount">-{payment.amount} ₽</span>
                </li>
              ))
            ) : (
              <p>Нет зарегистрированных обязательных платежей.</p>
            )}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;