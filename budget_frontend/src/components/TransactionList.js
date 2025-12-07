
import React from 'react';

const TransactionList = ({ transactions, title }) => {
  if (!transactions || transactions.length === 0) {
    return (
      <div className="card">
        <h3>{title}</h3>
        <p>Пока нет транзакций.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="card-header">
        <h3>{title}</h3>
      </div>
      <ul className="list-unstyled">
        {transactions.map((transaction) => (
          <li key={transaction.id} className="list-item">
            <div>
              <strong>{transaction.description}</strong>
              <br />
              <small>{transaction.date} - {transaction.added_by}</small>
            </div>
            <span className={transaction.type === 'income' ? 'income-amount' : 'expense-amount'}>
              {transaction.type === 'income' ? '+' : '-'} {transaction.amount} ₽
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default TransactionList;