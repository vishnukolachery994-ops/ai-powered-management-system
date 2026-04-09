import React, { useState, useEffect } from 'react';
import Login from './components/login';
import Register from './components/Register';
import AdminDashboard from './components/AdminDashboard';
import UserDashboard from './components/UserDashboard';

/**
 * Requirement 1: RBAC & Authentication
 * Helper to decode JWT payload without external libraries.
 * Extracting 'role' and 'exp' to handle access control and auto-logout.
 */
const parseJwt = (token) => {
  try {
    return JSON.parse(atob(token.split('.')[1]));
  } catch (e) {
    return null;
  }
};

function App() {
  const [view, setView] = useState('login'); 
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userRole, setUserRole] = useState(null); 

  // 1. Persistence & Role Recovery
  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      const decoded = parseJwt(token);
      
      // Check if token exists and is not expired
      if (decoded && decoded.exp * 1000 > Date.now()) {
        setIsLoggedIn(true);
        // Map the backend role (e.g., 'Admin' or 'User')
        setUserRole(decoded.role); 
        
        // Auto-direct based on role
        setView(decoded.role === 'Admin' ? 'admin' : 'user');
      } else {
        // Clear session if token is invalid or expired
        localStorage.removeItem('token');
        setIsLoggedIn(false);
        setView('login');
      }
    }
  }, []);

  const handleLoginSuccess = () => {
    const token = localStorage.getItem('token');
    const decoded = parseJwt(token);
    
    setIsLoggedIn(true);
    const role = decoded?.role || 'User';
    setUserRole(role);
    
    // Redirect Admin to Dashboard, others to User Workspace
    setView(role === 'Admin' ? 'admin' : 'user');
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
    setUserRole(null);
    setView('login');
  };

  // --- 2. Authenticated View Logic ---
  if (isLoggedIn) {
    return (
      <div className="App" style={{ fontFamily: 'Segoe UI, Tahoma, Geneva, Verdana, sans-serif' }}>
        {/* Requirement 1: Navigation Guarding */}
        <nav style={styles.nav}>
          <span style={{ fontSize: '1.2rem', fontWeight: 'bold' }}>AI Knowledge System</span>
          <div>
            {/* Common Access */}
            <button 
              onClick={() => setView('user')} 
              style={{
                ...styles.navBtn, 
                borderBottom: view === 'user' ? '2px solid #3498db' : 'none',
                color: view === 'user' ? '#3498db' : 'white'
              }}
            >
              Workspace
            </button>

            {/* RBAC: Only show Admin Panel link if the role is 'Admin' */}
            {userRole === 'Admin' && (
              <button 
                onClick={() => setView('admin')} 
                style={{
                  ...styles.navBtn, 
                  borderBottom: view === 'admin' ? '2px solid #3498db' : 'none',
                  color: view === 'admin' ? '#3498db' : 'white'
                }}
              >
                Admin Panel
              </button>
            )}
            
            <button onClick={handleLogout} style={styles.logoutBtn}>Logout</button>
          </div>
        </nav>

        <main style={{ padding: '30px', maxWidth: '1200px', margin: '0 auto' }}>
          {/* Security Guard: Double-check role before rendering Admin component */}
          {view === 'admin' && userRole === 'Admin' ? (
            <AdminDashboard />
          ) : (
            <UserDashboard />
          )}
        </main>
      </div>
    );
  }

  // --- 3. Unauthenticated View Logic (Login/Register) ---
  return (
    <div className="App">
      {view === 'register' ? (
        <Register onSwitchToLogin={() => setView('login')} />
      ) : (
        <Login 
          onLoginSuccess={handleLoginSuccess} 
          onSwitchToRegister={() => setView('register')} 
        />
      )}
    </div>
  );
}

const styles = {
  nav: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '15px 60px',
    backgroundColor: '#2c3e50',
    color: 'white',
    boxShadow: '0 2px 10px rgba(0,0,0,0.2)'
  },
  navBtn: {
    marginLeft: '20px',
    padding: '10px 5px',
    cursor: 'pointer',
    backgroundColor: 'transparent',
    border: 'none',
    fontWeight: '600',
    fontSize: '1rem',
    transition: '0.3s'
  },
  logoutBtn: {
    marginLeft: '40px',
    padding: '8px 20px',
    cursor: 'pointer',
    backgroundColor: '#e74c3c',
    color: 'white',
    border: 'none',
    borderRadius: '6px',
    fontWeight: 'bold',
    transition: '0.2s'
  }
};

export default App;