import React, { useState, useEffect, useRef } from 'react';
import { documentAPI, analyticsAPI, authAPI, taskAPI } from '../services/api';

const AdminDashboard = () => {
  // --- State for Analytics & Documents ---
  const [stats, setStats] = useState({ total_tasks: 0, pending_tasks: 0, completed_tasks: 0, top_searches: [] });
  const [file, setFile] = useState(null);
  const [docDescription, setDocDescription] = useState('');
  const [loading, setLoading] = useState(false);
  
  // --- State for Task Management ---
  const [users, setUsers] = useState([]); // Filtered to non-admin users
  const [allTasks, setAllTasks] = useState([]); // Read-only system overview
  const [taskData, setTaskData] = useState({ title: '', description: '', assigned_to_id: '' });
  const [taskLoading, setTaskLoading] = useState(false);

  const fileInputRef = useRef(null);

  // 1. Initial Data Load
  useEffect(() => {
    loadAnalytics();
    loadUsers();
    loadAllTasks();
  }, []);

  const loadAnalytics = async () => {
    try {
      const response = await analyticsAPI.getStats();
      setStats(response.data);
    } catch (err) {
      console.error("Failed to load analytics", err);
    }
  };

  const loadAllTasks = async () => {
    try {
      // Admin retrieves all tasks for monitoring purposes
      const response = await taskAPI.getTasks(); 
      setAllTasks(response.data);
    } catch (err) {
      console.error("Failed to load system tasks", err);
    }
  };

  const loadUsers = async () => {
    try {
      const response = await authAPI.getAllUsers();
      /**
       * Requirement 1 & 5: Filter the dropdown.
       * According to sql_models.py, we check role_id.
       * 1 is typically Admin, 2 is User.
       */
      const filteredUsers = response.data.filter(u => u.role_id !== 1);
      setUsers(filteredUsers);
    } catch (err) {
      console.error("Failed to load users for assignment", err);
    }
  };

  // 2. Handle Document Upload (Requirement 3)
  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file || !docDescription) return alert("Please provide both file and description");

    setLoading(true);
    try {
      await documentAPI.upload(file, docDescription);
      alert("Document processed and stored in Vector DB!");
      setFile(null);
      setDocDescription('');
      if (fileInputRef.current) fileInputRef.current.value = "";
      loadAnalytics(); 
    } catch (err) {
      alert("Upload failed: " + (err.response?.data?.detail || "Server Error"));
    } finally {
      setLoading(false);
    }
  };

  // 3. Handle Task Creation (Requirement 5)
  const handleCreateTask = async (e) => {
    e.preventDefault();
    if (!taskData.title || !taskData.assigned_to_id) return alert("Title and Assignee are required");

    setTaskLoading(true);
    try {
      await taskAPI.createTask(taskData);
      alert("Task assigned successfully!");
      setTaskData({ title: '', description: '', assigned_to_id: '' }); 
      loadAnalytics(); 
      loadAllTasks(); 
    } catch (err) {
      alert("Failed to create task: " + (err.response?.data?.detail || "Server Error"));
    } finally {
      setTaskLoading(false);
    }
  };

  return (
    <div style={{ padding: '20px', fontFamily: 'sans-serif', maxWidth: '1200px', margin: '0 auto' }}>
      <header style={{ marginBottom: '30px', borderBottom: '2px solid #eee', paddingBottom: '10px' }}>
        <h1 style={{ color: '#2c3e50', margin: 0 }}>Admin Control Panel</h1>
        <p style={{ color: '#7f8c8d' }}>Knowledge Base Management & Employee Task Monitoring.</p>
      </header>

      {/* Analytics Section (Requirement 8) */}
      <section style={{ display: 'flex', gap: '20px', marginBottom: '40px' }}>
        <div style={styles.card}>
          <h3 style={styles.cardTitle}>Total Tasks</h3>
          <p style={styles.statNumber}>{stats.total_tasks}</p>
        </div>
        <div style={styles.card}>
          <h3 style={{ ...styles.cardTitle, color: '#f39c12' }}>Pending</h3>
          <p style={{ ...styles.statNumber, color: '#f39c12' }}>{stats.pending_tasks}</p>
        </div>
        <div style={styles.card}>
          <h3 style={{ ...styles.cardTitle, color: '#27ae60' }}>Completed</h3>
          <p style={{ ...styles.statNumber, color: '#27ae60' }}>{stats.completed_tasks}</p>
        </div>
      </section>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '30px', marginBottom: '40px' }}>
        {/* Task Assignment Section (Requirement 5) */}
        <section style={styles.section}>
          <h3 style={{ marginTop: 0 }}>Create & Assign Task</h3>
          <form onSubmit={handleCreateTask}>
            <input 
              type="text" placeholder="Task Title" value={taskData.title}
              onChange={(e) => setTaskData({...taskData, title: e.target.value})}
              style={styles.input}
            />
            <textarea 
              placeholder="Instructions for the user..." value={taskData.description}
              onChange={(e) => setTaskData({...taskData, description: e.target.value})}
              style={{ ...styles.input, height: '80px' }}
            />
            <select 
              value={taskData.assigned_to_id}
              onChange={(e) => setTaskData({...taskData, assigned_to_id: e.target.value})}
              style={styles.input}
            >
              <option value="">Select...</option>
              {users.map(u => (
                <option key={u.id} value={u.id}>{u.username} (ID: {u.id})</option>
              ))}
            </select>
            <button 
              type="submit" disabled={taskLoading}
              style={{ ...styles.button, backgroundColor: taskLoading ? '#95a5a6' : '#27ae60' }}
            >
              {taskLoading ? "Assigning..." : "Assign Task"}
            </button>
          </form>
        </section>

        {/* Knowledge Base Section (Requirement 3) */}
        <section style={styles.section}>
          <h3 style={{ marginTop: 0 }}>Knowledge Base (AI Upload)</h3>
          <form onSubmit={handleUpload}>
            <input 
              type="text" placeholder="Document Label (e.g., HR Handbook)" value={docDescription}
              onChange={(e) => setDocDescription(e.target.value)}
              style={styles.input}
            />
            <div style={{ marginBottom: '15px' }}>
              <label style={{ fontSize: '0.85rem', color: '#666' }}>Upload Source (.pdf, .txt):</label>
              <input 
                type="file" ref={fileInputRef} accept=".pdf,.txt"
                onChange={(e) => setFile(e.target.files[0])} 
                style={{ marginTop: '5px', display: 'block' }}
              />
            </div>
            <button 
              type="submit" disabled={loading}
              style={{ ...styles.button, backgroundColor: loading ? '#95a5a6' : '#3498db' }}
            >
              {loading ? "Processing AI..." : "Upload to Vector DB"}
            </button>
          </form>
        </section>
      </div>

      {/* System Task Overview (READ ONLY FOR ADMIN) */}
      <section style={{ ...styles.section, backgroundColor: '#fff' }}>
        <h3 style={{ marginTop: 0 }}>System-Wide Task Monitoring</h3>
        <p style={{ fontSize: '0.85rem', color: '#666', marginBottom: '10px' }}>
          * Read-only overview. Task status is managed exclusively by the assigned Users.
        </p>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', marginTop: '10px' }}>
            <thead>
              <tr style={{ backgroundColor: '#f8f9fa', borderBottom: '2px solid #eee' }}>
                <th style={styles.th}>Task Title</th>
                <th style={styles.th}>Assigned User</th>
                <th style={styles.th}>Status</th>
              </tr>
            </thead>
            <tbody>
              {allTasks.length > 0 ? allTasks.map(t => (
                <tr key={t.id} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={styles.td}>{t.title}</td>
                  <td style={styles.td}>{t.assigned_user?.username || `User ${t.assigned_to}`}</td>
                  <td style={styles.td}>
                    {/* Display status as a static badge with no click functionality */}
                    <span style={{ 
                      ...styles.badge, 
                      backgroundColor: t.status === 'Completed' ? '#d4edda' : '#fff3cd',
                      color: t.status === 'Completed' ? '#155724' : '#856404'
                    }}>
                      {t.status}
                    </span>
                  </td>
                </tr>
              )) : (
                <tr><td colSpan="3" style={{ padding: '20px', textAlign: 'center', color: '#999' }}>No tasks found in the system.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* Search Insights (Requirement 8) */}
      <section style={{ marginTop: '40px' }}>
        <h3 style={{ color: '#2c3e50' }}>Top AI Search Insights</h3>
        <div style={styles.listContainer}>
          {stats.top_searches?.length > 0 ? (
            stats.top_searches.map((s, i) => (
              <div key={i} style={{ padding: '12px', borderBottom: i === stats.top_searches.length - 1 ? 'none' : '1px solid #eee', display: 'flex', justifyContent: 'space-between' }}>
                <span style={{ color: '#34495e' }}>🔍 <strong>{s.query}</strong></span>
                <span style={{ backgroundColor: '#ebf5fb', padding: '2px 8px', borderRadius: '4px', fontSize: '0.9rem', color: '#2980b9' }}>{s.count} hits</span>
              </div>
            ))
          ) : <p style={{ color: '#95a5a6' }}>No AI search data available.</p>}
        </div>
      </section>
    </div>
  );
};

const styles = {
  card: { flex: 1, padding: '20px', border: '1px solid #e1e4e8', borderRadius: '12px', textAlign: 'center', backgroundColor: '#fff', boxShadow: '0 2px 4px rgba(0,0,0,0.02)' },
  cardTitle: { margin: '0 0 10px 0', fontSize: '1rem', color: '#586069' },
  statNumber: { fontSize: '32px', fontWeight: 'bold', margin: 0 },
  section: { padding: '25px', border: '1px solid #e1e4e8', borderRadius: '12px', backgroundColor: '#f6f8fa' },
  input: { display: 'block', width: '100%', padding: '12px', marginBottom: '15px', borderRadius: '6px', border: '1px solid #d1d5da', boxSizing: 'border-box', fontSize: '1rem' },
  button: { width: '100%', padding: '12px', color: 'white', border: 'none', borderRadius: '6px', fontWeight: 'bold', cursor: 'pointer', transition: '0.2s' },
  listContainer: { backgroundColor: '#fff', border: '1px solid #e1e4e8', borderRadius: '12px', padding: '10px' },
  th: { textAlign: 'left', padding: '15px', color: '#24292e' },
  td: { padding: '15px', color: '#444' },
  badge: { padding: '5px 12px', borderRadius: '20px', fontSize: '0.75rem', fontWeight: 'bold', textTransform: 'uppercase' }
};

export default AdminDashboard;