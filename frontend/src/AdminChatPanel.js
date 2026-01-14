import React, { useState, useEffect, useRef } from 'react';
import { jwtDecode } from 'jwt-decode';

const AdminChatPanel = ({ allUsers }) => {
  const [conversations, setConversations] = useState({});
  const [activeUserUuid, setActiveUserUuid] = useState(null);
  const [inputValue, setInputValue] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  
  const ws = useRef(null);

  const getUsername = (uuid) => {
    const user = allUsers.find(u => u.uuid === uuid);
    return user ? user.username : uuid.substring(0, 8);
  };

  useEffect(() => {
    const token = localStorage.getItem('jwtToken');
    if (!token) return;
    const decoded = jwtDecode(token);
    const adminUuid = decoded.uuid || decoded.sub;

    ws.current = new WebSocket(`ws://localhost/ws/admin/${adminUuid}`);

    ws.current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        
        if (data.type === "CLIENT_MESSAGE" || data.type === "BOT_RESPONSE") {
          const senderUuid = data.sender === "Bot" ? data.target : data.sender;
          const text = data.type === "BOT_RESPONSE" 
             ? `[Bot to User]: ${data.content}`
             : `[User]: ${data.content}`;

          setConversations(prev => {
            const userHistory = prev[senderUuid] || [];
            return {
              ...prev,
              [senderUuid]: [...userHistory, { sender: data.sender, text: text }]
            };
          });
          
        }
      } catch (err) {
        console.error("Invalid JSON from server", event.data);
      }
    };

    return () => {
      if(ws.current) ws.current.close();
    };
  }, [allUsers]);

  const sendReply = () => {
    if (!activeUserUuid || !inputValue.trim()) return;

    // Admin Protocol: { "target_user": "uuid", "message": "..." }
    const payload = JSON.stringify({
      target_user: activeUserUuid,
      message: inputValue
    });

    ws.current.send(payload);

    // Update Local UI
    setConversations(prev => ({
      ...prev,
      [activeUserUuid]: [...prev[activeUserUuid], { sender: "Me", text: inputValue }]
    }));
    setInputValue("");
  };

  if (!isOpen) {
    return (
      <button 
        onClick={() => setIsOpen(true)}
        style={{
          position: 'fixed', bottom: '20px', left: '20px',
          padding: '10px 20px', backgroundColor: '#343a40', color: 'white',
          border: 'none', borderRadius: '5px', cursor: 'pointer'
        }}
      >
        Admin Chat Panel ({Object.keys(conversations).length})
      </button>
    );
  }

  return (
    <div style={{
      position: 'fixed', bottom: '0', left: '0', width: '100%', height: '300px',
      backgroundColor: 'white', borderTop: '2px solid #343a40', display: 'flex',
      boxShadow: '0 -4px 10px rgba(0,0,0,0.1)', zIndex: 1000
    }}>
      
      <div style={{ width: '200px', borderRight: '1px solid #ccc', overflowY: 'auto', backgroundColor: '#f8f9fa' }}>
        <div style={{ padding: '10px', background: '#343a40', color: 'white', display: 'flex', justifyContent: 'space-between' }}>
          <span>Active Chats</span>
          <button onClick={() => setIsOpen(false)} style={{ background: 'none', border: 'none', color: 'white' }}>X</button>
        </div>
        {Object.keys(conversations).map(uuid => (
          <div 
            key={uuid} 
            onClick={() => setActiveUserUuid(uuid)}
            style={{
              padding: '10px', cursor: 'pointer', borderBottom: '1px solid #eee',
              backgroundColor: activeUserUuid === uuid ? '#e2e6ea' : 'white',
              fontWeight: conversations[uuid].some(m => m.sender !== 'Me' && m.sender !== 'Bot') ? 'bold' : 'normal'
            }}
          >
            {getUsername(uuid)}
          </div>
        ))}
        {Object.keys(conversations).length === 0 && <p style={{padding:'10px', fontSize:'12px'}}>No active chats</p>}
      </div>

      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {activeUserUuid ? (
          <>
            <div style={{ padding: '10px', background: '#eee', borderBottom: '1px solid #ccc' }}>
              Chatting with: <strong>{getUsername(activeUserUuid)}</strong>
            </div>
            
            <div style={{ flex: 1, padding: '10px', overflowY: 'auto' }}>
              {(conversations[activeUserUuid] || []).map((msg, idx) => (
                <div key={idx} style={{ marginBottom: '5px', color: msg.sender === 'Me' ? 'blue' : (msg.text.includes('[Bot') ? 'gray' : 'green') }}>
                   {msg.text}
                </div>
              ))}
            </div>

            <div style={{ padding: '10px', borderTop: '1px solid #ccc', display: 'flex' }}>
              <input 
                type="text" 
                value={inputValue}
                onChange={e => setInputValue(e.target.value)}
                placeholder="Reply to user..."
                style={{ flex: 1, marginRight: '10px' }}
              />
              <button onClick={sendReply}>Send</button>
            </div>
          </>
        ) : (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%' }}>
            Select a user to start chatting
          </div>
        )}
      </div>
    </div>
  );
};

export default AdminChatPanel;