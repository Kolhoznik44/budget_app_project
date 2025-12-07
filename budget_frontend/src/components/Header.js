
import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Header = () => {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="navbar">
      <div className="container">
        <Link to="/" className="navbar-brand">Семейный Бюджет</Link>
        <ul className="navbar-nav">
          {isAuthenticated ? (
            <>
              <li className="nav-item current-user-info">
                Привет, <span>{user?.username}!</span>
              </li>
              <li className="nav-item">
                <Link to="/dashboard" className="nav-link">Панель</Link>
              </li>
              <li className="nav-item">
                <Link to="/add-income" className="nav-link">Доход</Link>
              </li>
              <li className="nav-item">
                <Link to="/add-expense" className="nav-link">Расход</Link>
              </li>
              <li className="nav-item">
                <Link to="/obligatory-payments" className="nav-link">Платежи</Link>
              </li>
              <li className="nav-item">
                <Link to="/couple-settings" className="nav-link">Пара</Link>
              </li>
              <li className="nav-item">
                <button onClick={handleLogout} className="btn btn-secondary">Выйти</button>
              </li>
            </>
          ) : (
            <>
              <li className="nav-item">
                <Link to="/login" className="nav-link">Войти</Link>
              </li>
              <li className="nav-item">
                <Link to="/register" className="nav-link">Регистрация</Link>
              </li>
            </>
          )}
        </ul>
      </div>
    </nav>
  );
};

export default Header;