import React, { useState } from 'react';
import { authAPI } from '../services/api';

const Login = ({ onLoginSuccess, onSwitchToRegister }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await authAPI.login({ username, password });
      
      // Store the JWT token for the Axios interceptor in api.js to use
      localStorage.setItem('token', response.data.access_token);
      
      alert("Login Successful!");
      onLoginSuccess(); // This triggers the view change in App.js
    } catch (err) {
      console.error("Login Error:", err.response?.data);
      alert("Login failed: " + (err.response?.data?.detail || "Invalid credentials"));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <form onSubmit={handleLogin} style={styles.form}>
        <h2 style={{ marginBottom: '20px' }}>AI Task Manager Login</h2>
        
        <div style={styles.inputGroup}>
          <input 
            type="text" 
            placeholder="Username" 
            value={username}
            onChange={(e) => setUsername(e.target.value)} 
            required
            style={styles.input}
          />
        </div>

        <div style={styles.inputGroup}>
          <input 
            type="password" 
            placeholder="Password" 
            value={password}
            onChange={(e) => setPassword(e.target.value)} 
            required
            style={styles.input}
          />
        </div>

        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Logging in..." : "Login"}
        </button>

        {/* This link triggers the setView('register') function in App.js */}
        <p onClick={onSwitchToRegister} style={styles.toggleText}>
          Don't have an account? <span style={{ textDecoration: 'underline' }}>Register here.</span>
        </p>
      </form>
    </div>
  );
};

// Simple inline styles to ensure the UI looks clean
const styles = {
  container: {
    display: 'flex',
    justifyContent: 'center',
    alignItems: 'center',
    minHeight: '80vh'
  },
  form: {
    padding: '40px',
    border: '1px solid #ddd',
    borderRadius: '12px',
    width: '350px',
    textAlign: 'center',
    boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
    backgroundColor: '#fff'
  },
  inputGroup: {
    marginBottom: '15px'
  },
  input: {
    width: '100%',
    padding: '12px',
    borderRadius: '4px',
    border: '1px solid #ccc',
    boxSizing: 'border-box'
  },
  button: {
    width: '100%',
    padding: '12px',
    backgroundColor: '#007bff',
    color: 'white',
    border: 'none',
    borderRadius: '4px',
    cursor: 'pointer',
    fontSize: '16px'
  },
  toggleText: {
    marginTop: '20px',
    color: '#007bff',
    cursor: 'pointer',
    fontSize: '14px'
  }
};

export default Login;