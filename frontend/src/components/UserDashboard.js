import React, { useState, useEffect } from 'react';
import { aiAPI, taskAPI } from '../services/api';

const UserDashboard = () => {
  const [query, setQuery] = useState('');
  const [aiResponse, setAiResponse] = useState('');
  const [tasks, setTasks] = useState([]);
  const [filter, setFilter] = useState(''); 
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [actionLoading, setActionLoading] = useState(null);

  // Requirement 1: Retrieve role from localStorage/Token to verify identity
  const [userRole, setUserRole] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        setUserRole(payload.role); // 'Admin' or 'User'
      } catch (e) {
        console.error("Failed to parse role from token");
      }
    }
    fetchUserTasks();
  }, [filter]);

  const fetchUserTasks = async () => {
    try {
      setError(null);
      const response = await taskAPI.getTasks({ status: filter });
      setTasks(response.data);
    } catch (err) {
      console.error("Error fetching tasks", err);
      setError("Could not load tasks. Please check your connection.");
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const response = await aiAPI.search(query);
      setAiResponse(response.data.answer);
    } catch (err) {
      setAiResponse("AI Error: Could not retrieve answer.");
    } finally {
      setLoading(false);
    }
  };

  const handleMarkCompleted = async (taskId) => {
    // SECURITY: Extra check to ensure Admins can't trigger this via console
    if (userRole !== 'User') {
      alert("Unauthorized: Only employees can mark tasks as finished.");
      return;
    }

    setActionLoading(taskId);
    try {
      await taskAPI.updateTaskStatus(taskId, 'Completed');
      fetchUserTasks();
    } catch (err) {
      alert("Failed to update status.");
    } finally {
      setActionLoading(null);
    }
  };

  return (
    <div style={{ padding: '20px', maxWidth: '1100px', margin: '0 auto', fontFamily: '"Segoe UI", Roboto, sans-serif' }}>
      <header style={{ borderBottom: '2px solid #eee', marginBottom: '30px', paddingBottom: '10px' }}>
        <h1 style={{ color: '#2c3e50', margin: 0 }}>Employee Workspace</h1>
        <p style={{ color: '#7f8c8d', marginTop: '5px' }}>Use AI insights to complete your assigned tasks.</p>
      </header>

      {/* AI Search Section */}
      <section style={styles.aiContainer}>
        <h3 style={{ marginTop: 0 }}>Knowledge Base AI Assistant</h3>
        <form onSubmit={handleSearch} style={{ display: 'flex', gap: '10px' }}>
          <input 
            type="text" 
            placeholder="Search policies..." 
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            style={styles.mainInput}
          />
          <button type="submit" disabled={loading} style={styles.primaryBtn}>
            {loading ? "Analyzing..." : "Ask AI"}
          </button>
        </form>
        {aiResponse && (
          <div style={styles.aiBox}>
            <button onClick={() => setAiResponse('')} style={styles.closeBtn}>✕</button>
            <strong style={{ color: '#007bff', fontSize: '1.1rem' }}>AI Insights:</strong>
            <p style={{ marginTop: '10px', color: '#34495e', lineHeight: '1.6' }}>{aiResponse}</p>
          </div>
        )}
      </section>

      {/* Task Management Section */}
      <section>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
          <h3 style={{ margin: 0 }}>My Assigned Tasks</h3>
          <div>
            <select onChange={(e) => setFilter(e.target.value)} value={filter} style={styles.select}>
              <option value="">All Tasks</option>
              <option value="Pending">Pending</option>
              <option value="Completed">Completed</option>
            </select>
          </div>
        </div>
        
        <div style={{ overflowX: 'auto', border: '1px solid #ddd', borderRadius: '8px', backgroundColor: '#fff' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ background: '#f8f9fa', textAlign: 'left' }}>
                <th style={styles.th}>Task Title</th>
                <th style={styles.th}>Status</th>
                <th style={styles.th}>Details</th>
                <th style={styles.th}>Action</th>
              </tr>
            </thead>
            <tbody>
              {tasks.length > 0 ? tasks.map(task => (
                <tr key={task.id} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ ...styles.td, fontWeight: '600' }}>{task.title}</td>
                  <td style={styles.td}>
                    <span style={{ 
                      ...styles.badge, 
                      backgroundColor: task.status === 'Completed' ? '#d4edda' : '#fff3cd'
                    }}>
                      {task.status}
                    </span>
                  </td>
                  <td style={{ ...styles.td, color: '#7f8c8d' }}>{task.description}</td>
                  <td style={styles.td}>
                    {/* UPDATED LOGIC: Only show button if status is Pending AND user is not an Admin */}
                    {task.status === 'Pending' && userRole === 'User' ? (
                      <button 
                        onClick={() => handleMarkCompleted(task.id)}
                        disabled={actionLoading === task.id}
                        style={{ ...styles.statusBtn, backgroundColor: '#27ae60' }}
                      >
                        {actionLoading === task.id ? '...' : 'Mark Done'}
                      </button>
                    ) : task.status === 'Completed' ? (
                      <span style={{ color: '#27ae60', fontWeight: 'bold' }}>✓ Task Finished</span>
                    ) : (
                      <span style={{ color: '#95a5a6', fontStyle: 'italic' }}>View Only (Admin)</span>
                    )}
                  </td>
                </tr>
              )) : (
                <tr><td colSpan="4" style={{ padding: '30px', textAlign: 'center' }}>No assignments found.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};

const styles = {
  aiContainer: { marginBottom: '40px', padding: '25px', background: '#f1f4f9', borderRadius: '12px' },
  mainInput: { flex: 1, padding: '12px', borderRadius: '8px', border: '1px solid #ced4da' },
  primaryBtn: { padding: '10px 25px', background: '#3498db', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' },
  aiBox: { marginTop: '20px', padding: '20px', background: '#fff', borderLeft: '5px solid #3498db', borderRadius: '4px', position: 'relative' },
  closeBtn: { position: 'absolute', top: '10px', right: '10px', background: 'none', border: 'none', cursor: 'pointer' },
  select: { padding: '8px 12px', borderRadius: '6px', border: '1px solid #ddd' },
  th: { padding: '15px', borderBottom: '2px solid #eee' },
  td: { padding: '15px' },
  badge: { padding: '5px 12px', borderRadius: '20px', fontSize: '0.75rem', fontWeight: 'bold' },
  statusBtn: { padding: '6px 14px', color: 'white', border: 'none', borderRadius: '6px', cursor: 'pointer' }
};

export default UserDashboard;