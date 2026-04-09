import React, { useState } from 'react';
import axios from 'axios';

const Register = ({ onSwitchToLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRegister = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await axios.post(
        'http://127.0.0.1:8000/auth/signup',
        { username, password },
        { headers: { 'Content-Type': 'application/json' } }
      );

      alert("Registration successful! You can now log in.");
      // This switches the view in the parent component immediately
      onSwitchToLogin(); 

    } catch (err) {
      console.error("❌ Signup Error:", err.response?.data);
      const errorMsg = err.response?.data?.detail || "Could not connect to server";
      alert("Registration failed: " + (typeof errorMsg === 'string' ? errorMsg : JSON.stringify(errorMsg)));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container" style={styles.container}>
      <form onSubmit={handleRegister} style={styles.form}>
        <h2 style={{ marginBottom: '20px' }}>Create Account</h2>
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
          {loading ? "Registering..." : "Sign Up"}
        </button>
        
        {/* onClick prevents page refresh and stays in the same tab */}
        <p onClick={onSwitchToLogin} style={styles.toggleText}>
          Already have an account? <span style={{ textDecoration: 'underline' }}>Login here.</span>
        </p>
      </form>
    </div>
  );
};

const styles = {
  container: { display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '80vh' },
  form: { padding: '40px', border: '1px solid #ddd', borderRadius: '12px', width: '350px', textAlign: 'center', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' },
  inputGroup: { marginBottom: '15px' },
  input: { width: '100%', padding: '12px', borderRadius: '4px', border: '1px solid #ccc', boxSizing: 'border-box' },
  button: { width: '100%', padding: '12px', backgroundColor: '#28a745', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '16px', fontWeight: 'bold' },
  toggleText: { cursor: 'pointer', color: '#007bff', marginTop: '20px', fontSize: '14px' }
};

export default Register;