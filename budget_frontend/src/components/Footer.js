
import React from 'react';

const Footer = () => {
  return (
    <footer className="footer">
      <div className="container">
        <p>&copy; {new Date().getFullYear()} Семейный Бюджет. Все права защищены.</p>
      </div>
    </footer>
  );
};

export default Footer;