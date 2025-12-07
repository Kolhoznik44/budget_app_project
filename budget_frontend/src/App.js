
import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import PrivateRoute from './components/PrivateRoute';
import Header from './components/Header';
import Footer from './components/Footer';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import AddIncomePage from './pages/AddIncomePage';
import AddExpensePage from './pages/AddExpensePage';
import ObligatoryPaymentsPage from './pages/ObligatoryPaymentsPage';
import CoupleSettingsPage from './pages/CoupleSettingsPage';

function App() {
  return (
    <Router>
      <AuthProvider>
        <Header />
        <main style={{ flex: 1, padding: '20px 0' }}> {/* flex: 1 для прижатия футера */}
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/" element={<PrivateRoute><DashboardPage /></PrivateRoute>} />
            <Route path="/dashboard" element={<PrivateRoute><DashboardPage /></PrivateRoute>} />
            <Route path="/add-income" element={<PrivateRoute><AddIncomePage /></PrivateRoute>} />
            <Route path="/add-expense" element={<PrivateRoute><AddExpensePage /></PrivateRoute>} />
            <Route path="/obligatory-payments" element={<PrivateRoute><ObligatoryPaymentsPage /></PrivateRoute>} />
            <Route path="/couple-settings" element={<PrivateRoute><CoupleSettingsPage /></PrivateRoute>} />
            {/* Можно добавить 404 страницу */}
            <Route path="*" element={<h1 className="container">404: Страница не найдена</h1>} />
          </Routes>
        </main>
        <Footer />
      </AuthProvider>
    </Router>
  );
}

export default App;
