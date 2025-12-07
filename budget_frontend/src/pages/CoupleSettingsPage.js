
import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { useAuth } from '../context/AuthContext';

const CoupleSettingsPage = () => {
  const { /* user, setUser */ } = useAuth();
  const [couple, setCouple] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [inviteIdentifier, setInviteIdentifier] = useState('');
  const [inviteError, setInviteError] = useState('');
  const [inviteSuccess, setInviteSuccess] = useState('');

  const fetchCouple = async () => {
    try {
      const response = await api.get('couple/');
      setCouple(response.data);
    } catch (err) {
      console.error('Ошибка при получении данных о паре:', err.response?.data || err.message);
      setError('Не удалось загрузить информацию о паре. Возможно, ваша пара еще не создана или произошла ошибка.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCouple();
  }, []);

  const handleInviteSecondUser = async (e) => {
    e.preventDefault();
    setInviteError('');
    setInviteSuccess('');
    try {
      const response = await api.post('couple/', { second_user_identifier: inviteIdentifier });
      setCouple(response.data); // Обновляем данные о паре
      setInviteSuccess(`Пользователь ${inviteIdentifier} успешно добавлен в вашу пару!`);
      setInviteIdentifier('');
    } catch (err) {
      console.error('Ошибка при приглашении второго пользователя:', err.response?.data || err.message);
      setInviteError(err.response?.data?.detail || 'Не удалось пригласить второго пользователя.');
    }
  };

  if (loading) return <div className="container">Загрузка настроек пары...</div>;
  if (error) return <div className="container error-message">{error}</div>;

  const user1Name = couple?.user1?.username || 'Неизвестно';
  const user2Name = couple?.user2?.username || 'Ожидает присоединения';

  return (
    <div className="container">
      <h1>Настройки Пары</h1>

      <div className="card">
        <div className="card-header">
          <h3>Информация о Вашей Паре</h3>
        </div>
        <p><strong>Участник 1:</strong> {user1Name}</p>
        <p><strong>Участник 2:</strong> {user2Name}</p>

        {!couple?.user2 && (
          <>
            <p>Ваша пара пока состоит из одного участника. Вы можете пригласить второго, введя его имя пользователя или email:</p>
            <form onSubmit={handleInviteSecondUser} className="flex-column gap-md">
              <div className="form-group">
                <label htmlFor="inviteIdentifier">Имя пользователя или Email второго участника:</label>
                <input
                  type="text"
                  id="inviteIdentifier"
                  value={inviteIdentifier}
                  onChange={(e) => setInviteIdentifier(e.target.value)}
                  placeholder="Введите имя пользователя или email"
                  required
                />
              </div>
              {inviteError && <p className="error-message">{inviteError}</p>}
              {inviteSuccess && <p style={{ color: 'var(--accent-color)' }}>{inviteSuccess}</p>}
              <button type="submit" className="btn btn-primary">Пригласить</button>
            </form>
          </>
        )}
        {couple?.user2 && <p>Ваша пара полностью сформирована!</p>}
      </div>
    </div>
  );
};

export default CoupleSettingsPage;