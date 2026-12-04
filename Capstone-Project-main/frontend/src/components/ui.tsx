import React from 'react'

interface CardProps {
  title: string
  value: string | number
  subtitle?: string
}

export const Card: React.FC<CardProps> = ({ title, value, subtitle }) => (
  <div style={{
    border: '1px solid #e0e0e0',
    borderRadius: '8px',
    padding: '20px',
    minWidth: '200px',
    backgroundColor: '#f9f9f9'
  }}>
    <div style={{ fontSize: '12px', color: '#666', textTransform: 'uppercase', marginBottom: '8px' }}>
      {title}
    </div>
    <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#333' }}>
      {value}
    </div>
    {subtitle && <div style={{ fontSize: '12px', color: '#999', marginTop: '8px' }}>{subtitle}</div>}
  </div>
)

interface TableProps {
  headers: string[]
  rows: (string | number | React.ReactNode)[][]
}

export const Table: React.FC<TableProps> = ({ headers, rows }) => (
  <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '20px' }}>
    <thead>
      <tr style={{ backgroundColor: '#f0f0f0', borderBottom: '2px solid #ddd' }}>
        {headers.map((h, i) => (
          <th key={i} style={{ padding: '12px', textAlign: 'left', fontWeight: '600' }}>
            {h}
          </th>
        ))}
      </tr>
    </thead>
    <tbody>
      {rows.map((row, i) => (
        <tr key={i} style={{ borderBottom: '1px solid #eee', hover: { backgroundColor: '#f9f9f9' } }}>
          {row.map((cell, j) => (
            <td key={j} style={{ padding: '12px', fontSize: '14px' }}>
              {cell}
            </td>
          ))}
        </tr>
      ))}
    </tbody>
  </table>
)

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger'
}

export const Button: React.FC<ButtonProps> = ({ variant = 'primary', children, ...props }) => {
  const styles: Record<string, React.CSSProperties> = {
    primary: { backgroundColor: '#0066cc', color: 'white' },
    secondary: { backgroundColor: '#e0e0e0', color: '#333' },
    danger: { backgroundColor: '#d32f2f', color: 'white' }
  }
  
  return (
    <button
      style={{
        padding: '10px 20px',
        border: 'none',
        borderRadius: '4px',
        cursor: 'pointer',
        fontSize: '14px',
        fontWeight: '500',
        ...styles[variant]
      }}
      {...props}
    >
      {children}
    </button>
  )
}

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {}

export const Input: React.FC<InputProps> = (props) => (
  <input
    style={{
      padding: '10px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      width: '100%',
      boxSizing: 'border-box'
    }}
    {...props}
  />
)

interface SelectProps extends React.SelectHTMLAttributes<HTMLSelectElement> {}

export const Select: React.FC<SelectProps> = (props) => (
  <select
    style={{
      padding: '10px',
      border: '1px solid #ddd',
      borderRadius: '4px',
      fontSize: '14px',
      width: '100%',
      boxSizing: 'border-box'
    }}
    {...props}
  />
)
