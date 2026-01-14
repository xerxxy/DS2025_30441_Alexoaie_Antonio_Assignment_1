import React, { useState, useEffect } from 'react';
import apiClient, { setAuthToken } from './api';
import { jwtDecode } from 'jwt-decode';
import EnergyChart from './EnergyChart';
import ChatWidget from './ChatWidget';
import AdminChatPanel from './AdminChatPanel';


function LoginForm({ onLogin }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const formData = new URLSearchParams();
      formData.append('username', username);
      formData.append('password', password);

      const response = await apiClient.post('/api/auth/login', formData, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      });

      const { access_token, role, username: loggedInUsername } = response.data;
      
      localStorage.setItem('jwtToken', access_token);
      setAuthToken(access_token);
      onLogin({ role, username: loggedInUsername });

    } catch (err) {
      setError('Login eșuat. Verifică datele.');
      console.error(err);
    }
  };

  return (
    <div>
      <form onSubmit={handleSubmit}>
        <h2>Login</h2>
        {error && <p style={{ color: 'red' }}>{error}</p>}
        <div><label>Username:</label><input type="text" value={username} onChange={(e) => setUsername(e.target.value)} required /></div>
        <div><label>Password:</label><input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></div>
        <button type="submit">Login</button>
      </form>
    </div>
  );
}

function CreateUserForm({ onUserCreated, onError }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('client');
  const [success, setSuccess] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    onError(''); 
    setSuccess('');

    try {
      const payload = { username, password, role };
      await apiClient.post('/api/auth/register', payload, {
        headers: { 'Content-Type': 'application/json' },
      });

      setSuccess(`Contul pentru ${username} a fost creat!`);
      setUsername('');
      setPassword('');
      setRole('client');
      onUserCreated();

    } catch (err) {
      if (err.response && err.response.data && err.response.data.detail) {
        onError(err.response.data.detail);
      } else {
        onError('Crearea contului a eșuat.');
      }
      console.error(err);
    }
  };

  return (
    <div style={{ border: '1px solid #ccc', padding: '10px', marginTop: '20px' }}>
      <h3>Creare Utilizator Nou</h3>
      <form onSubmit={handleSubmit}>
        {success && <p style={{ color: 'green' }}>{success}</p>}
        <div><label>Username:</label><input type="text" value={username} onChange={(e) => setUsername(e.target.value)} required /></div>
        <div><label>Password:</label><input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></div>
        <div>
          <label>Rol:</label>
          <select value={role} onChange={(e) => setRole(e.target.value)}>
            <option value="client">Client</option>
            <option value="admin">Administrator</option>
          </select>
        </div>
        <button type="submit">Creează Cont</button>
      </form>
    </div>
  );
}

function ClientDashboard() {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // State to track which device's chart is currently open
  const [selectedDeviceId, setSelectedDeviceId] = useState(null);

  useEffect(() => {
    const fetchDevices = async () => {
      try {
        setLoading(true);
        const response = await apiClient.get('/api/devices/my-devices');
        setDevices(response.data);
      } catch (err) {
        setError('Nu am putut prelua dispozitivele.');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchDevices();
  }, []);

  const toggleChart = (uuid) => {
    if (selectedDeviceId === uuid) {
      setSelectedDeviceId(null); // Close if already open
    } else {
      setSelectedDeviceId(uuid); // Open this one
    }
  };

  if (loading) return <p>Se încarcă dispozitivele...</p>;
  if (error) return <p style={{ color: 'red' }}>{error}</p>;

  return (
    <div>
      <h1>Dashboard Client</h1>
      <h2>Dispozitivele Mele</h2>
      {devices.length === 0 ? <p>Nu ai niciun dispozitiv alocat.</p> : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {devices.map((device) => (
            <div key={device.uuid} style={{ border: '1px solid #ccc', padding: '15px', borderRadius: '5px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <h3>{device.name || device.description}</h3>
                  <p>Adresa: {device.address}</p>
                  <p>Consum Maxim: <strong>{device.max_hourly_energy_consumption} kWh</strong></p>
                </div>
                
                {/* --- THIS IS THE BUTTON YOU ARE MISSING --- */}
                <button 
                  onClick={() => toggleChart(device.uuid)}
                  style={{ 
                    padding: '8px 16px', 
                    backgroundColor: selectedDeviceId === device.uuid ? '#dc3545' : '#007bff', 
                    color: 'white', 
                    border: 'none', 
                    borderRadius: '4px',
                    cursor: 'pointer'
                  }}
                >
                  {selectedDeviceId === device.uuid ? 'Ascunde Grafic' : 'Vezi Grafic'}
                </button>
                {/* ------------------------------------------ */}
              </div>

              {/* Conditionally render the chart component inside the device card */}
              {selectedDeviceId === device.uuid && (
                <EnergyChart deviceId={device.uuid} />
              )}
            </div>
          ))}
        </div>
      )}
      <ChatWidget />
    </div>
  );
}

function AdminDashboard() {
  const [users, setUsers] = useState([]);
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [newDeviceName, setNewDeviceName] = useState('');
  const [newDeviceConsumption, setNewDeviceConsumption] = useState(0);
  const [assignDeviceUuid, setAssignDeviceUuid] = useState('');
  const [assignUserUuid, setAssignUserUuid] = useState('');
  const [assignSuccess, setAssignSuccess] = useState('');

  const fetchData = async () => {
    try {
      setLoading(true);
      setError('');
      const [userResponse, deviceResponse] = await Promise.all([
        apiClient.get('/api/users'),
        apiClient.get('/api/devices/all')
      ]);
      setUsers(userResponse.data);
      setDevices(deviceResponse.data);
    } catch (err) {
      setError('Nu am putut prelua datele de admin.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);


  const handleCreateDevice = async (e) => {
    e.preventDefault();
    try {
      const payload = { name: newDeviceName, max_consumption: parseFloat(newDeviceConsumption) };
      await apiClient.post('/api/devices', payload);
      setNewDeviceName('');
      setNewDeviceConsumption(0);
      fetchData();
    } catch (err) {
      setError('Eroare la crearea dispozitivului.');
    }
  };

 const handleDeleteUser = async (userUuid, username) => {
    if (!window.confirm(`Ești sigur că vrei să ștergi utilizatorul ${username}? Aceasta va de-aloca toate dispozitivele sale.`)) {
      return;
    }
    try {
      await apiClient.put(`/api/devices/deassign-by-user/${userUuid}`);
      await apiClient.delete(`/api/users/${userUuid}`);

      fetchData();
    } catch (err) {
      setError(`Eroare la ștergerea utilizatorului ${username}.`);
      console.error(err);
    }
  };
  const handleDeleteDevice = async (deviceUuid, deviceName) => {
    if (!window.confirm(`Ești sigur că vrei să ștergi dispozitivul ${deviceName}?`)) {
      return;
    }
    try {
      await apiClient.delete(`/api/devices/${deviceUuid}`);
      fetchData();
    } catch (err) {
      setError(`Eroare la ștergerea dispozitivului ${deviceName}.`);
    }
  };
  
  const handleAssignDevice = async (e) => {
    e.preventDefault();
    setAssignSuccess('');
    try {
      const payload = { user_uuid: assignUserUuid };
      await apiClient.put(`/api/devices/${assignDeviceUuid}/assign`, payload);
      
      setAssignSuccess('Dispozitivul a fost alocat cu succes!');
      setAssignDeviceUuid('');
      setAssignUserUuid('');
      fetchData();
    } catch (err) {
      setError('Eroare la alocarea dispozitivului. Verifică UUID-urile.');
    }
  };


  if (loading) return <p>Se încarcă datele de administrator...</p>;

  return (
    <div>
      <h1>Admin Dashboard</h1>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      
      <CreateUserForm onUserCreated={fetchData} onError={setError} />
      
      <div style={{ border: '1px solid #ccc', padding: '10px', marginTop: '20px' }}>
        <h3>Creare Dispozitiv Nou</h3>
        <form onSubmit={handleCreateDevice}>
          <div><label>Nume:</label><input type="text" value={newDeviceName} onChange={(e) => setNewDeviceName(e.target.value)} required /></div>
          <div><label>Consum Max:</label><input type="number" step="0.1" value={newDeviceConsumption} onChange={(e) => setNewDeviceConsumption(e.target.value)} required /></div>
          <button type="submit">Creează Dispozitiv</button>
        </form>
      </div>

      <div style={{ border: '1px solid #ccc', padding: '10px', marginTop: '20px' }}>
        <h3>Asociere Dispozitiv</h3>
        <p>Copiază UUID-urile din listele de mai jos.</p>
        {assignSuccess && <p style={{ color: 'green' }}>{assignSuccess}</p>}
        <form onSubmit={handleAssignDevice}>
          <div><label>Asignează Dispozitivul (UUID):</label><input type="text" value={assignDeviceUuid} onChange={(e) => setAssignDeviceUuid(e.target.value)} required /></div>
          <div><label>Către Utilizatorul (UUID):</label><input type="text" value={assignUserUuid} onChange={(e) => setAssignUserUuid(e.target.value)} required /></div>
          <button type="submit">Asociază</button>
        </form>
      </div>
      
      <hr style={{marginTop: '20px'}} />

      <h2>Toți Utilizatorii</h2>
      {users.length === 0 ? <p>Niciun utilizator înregistrat.</p> : (
        <ul style={{ listStyle: 'none', paddingLeft: 0 }}>
          {users.map((user) => (
            <li key={user.uuid} style={{ marginBottom: '5px', padding: '5px', border: '1px solid lightgray' }}>
              {user.username} ({user.role})
              <br/>
              <small>UUID: {user.uuid}</small>
              {user.role !== 'admin' && (
                <button 
                  onClick={() => handleDeleteUser(user.uuid, user.username)} 
                  style={{ marginLeft: '10px', color: 'red' }}
                >
                  Șterge
                </button>
              )}
            </li>
          ))}
        </ul>
      )}

      <h2>Toate Dispozitivele</h2>
      {devices.length === 0 ? <p>Niciun dispozitiv creat.</p> : (
        <ul style={{ listStyle: 'none', paddingLeft: 0 }}>
          {devices.map((device) => (
            <li key={device.uuid} style={{ marginBottom: '5px', padding: '5px', border: '1px solid lightgray' }}>
              <strong>{device.name}</strong> (Consum: {device.max_consumption})
              <br/>
              <small>UUID: {device.uuid}</small>
              <br/>
              {device.user_uuid ? 
                <em style={{ color: 'blue' }}> (Alocat lui {device.user_uuid})</em> : 
                <strong style={{ color: 'orange' }}> (Nealocat)</strong>
              }
              <button 
                onClick={() => handleDeleteDevice(device.uuid, device.name)} 
                style={{ marginLeft: '10px', color: 'red' }}
              >
                Șterge
              </button>
            </li>
          ))}
        </ul>
      )}
      <AdminChatPanel allUsers={users} />
    </div>
  );
}


function App() {
  const [user, setUser] = useState(null);
  
  useEffect(() => {
    const token = localStorage.getItem('jwtToken');
    if (token) {
      try {
        const decodedToken = jwtDecode(token);
        if (decodedToken.exp * 1000 > Date.now()) {
          setAuthToken(token);
          setUser({ role: decodedToken.role, username: decodedToken.sub });
        } else {
          localStorage.removeItem('jwtToken');
        }
      } catch (error) {
        localStorage.removeItem('jwtToken');
      }
    }
  }, []);

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem('jwtToken');
    setAuthToken(null);
  };
  
  if (user) {
    return (
      <div>
        <nav>
          <span>Bine ai venit, {user.username}! (Rol: {user.role})</span>
          <button onClick={handleLogout} style={{ marginLeft: '20px' }}>Logout</button>
        </nav>
        <hr />
        {user.role === 'admin' ? <AdminDashboard /> : <ClientDashboard />}
      </div>
    );
  }

  return (
    <div>
      <LoginForm onLogin={handleLogin} />
    </div>
  );
}

export default App;