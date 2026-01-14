import React, { useState, useEffect, useRef } from 'react';
import { jwtDecode } from 'jwt-decode';

const ChatWidget = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState("");
  const [chatMode, setChatMode] = useState("AI");
  const [isConnected, setIsConnected] = useState(false);
  const [hasToken, setHasToken] = useState(false);
  
  const [hasUnread, setHasUnread] = useState(false);

  const ws = useRef(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };
  useEffect(scrollToBottom, [messages]);

  const handleOpen = () => {
    setIsOpen(true);
    setHasUnread(false);
  };

  useEffect(() => {
      const token = localStorage.getItem('jwtToken');
      setHasToken(!!token);
      if (!token) return;
      
      const decoded = jwtDecode(token);
      const userUuid = decoded.uuid || decoded.sub;

      ws.current = new WebSocket(`ws://localhost/ws/chat/${userUuid}`);

      ws.current.onopen = () => {
        setIsConnected(true);
        setMessages(prev => [...prev, { sender: 'System', text: 'Connected to Support.' }]);
      };

      ws.current.onmessage = (event) => {
        const message = event.data;
        setMessages(prev => [...prev, { sender: 'Server', text: message }]);
        
        setIsOpen(prevIsOpen => {
            if (!prevIsOpen) {
                setHasUnread(true);
            }
            return prevIsOpen;
        });
      };

      ws.current.onclose = () => {
        setIsConnected(false);
        setMessages(prev => [...prev, { sender: 'System', text: 'Disconnected from Support.' }]);
        ws.current = null;
      };

      return () => {
          if (ws.current) ws.current.close();
      }
  }, []);

  const sendMessage = () => {
    if (!inputValue.trim() || !ws.current) return;
    const payload = JSON.stringify({ content: inputValue, mode: chatMode });
    ws.current.send(payload);
    setMessages(prev => [...prev, { sender: 'Me', text: inputValue }]);
    setInputValue("");
  };

  if (!isOpen) {
    return (
      <div style={{ position: 'fixed', bottom: '20px', right: '20px' }}>
        <button 
          onClick={handleOpen}
          style={{
            padding: '15px', borderRadius: '50%', backgroundColor: '#007bff', color: 'white',
            border: 'none', cursor: 'pointer', boxShadow: '0 4px 8px rgba(0,0,0,0.2)', fontSize: '20px',
            position: 'relative' 
          }}
        >
          💬
          {hasUnread && (
            <span style={{
              position: 'absolute', top: '0', right: '0',
              width: '12px', height: '12px',
              backgroundColor: 'red', borderRadius: '50%',
              border: '2px solid white'
            }} />
          )}
        </button>
      </div>
    );
  }

  return (
    <div style={{
      position: 'fixed', bottom: '20px', right: '20px', width: '300px', height: '400px',
      backgroundColor: 'white', border: '1px solid #ccc', borderRadius: '10px',
      boxShadow: '0 4px 12px rgba(0,0,0,0.3)', display: 'flex', flexDirection: 'column'
    }}>
      <div style={{ padding: '10px', backgroundColor: '#007bff', color: 'white', borderTopLeftRadius: '10px', borderTopRightRadius: '10px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span>Support Chat</span>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontSize: '12px', color: 'white', opacity: 0.95 }}>
            <span style={{ color: isConnected ? '#4caf50' : '#ffeb3b', marginRight: '6px' }}>{isConnected ? '●' : '●'}</span>
            {isConnected ? 'Connected' : (hasToken ? 'Disconnected' : 'Login required')}
          </span>
          <button onClick={() => setIsOpen(false)} style={{ background: 'none', border: 'none', color: 'white', cursor: 'pointer' }}>X</button>
        </div>
      </div> 

      <div style={{ padding: '5px', borderBottom: '1px solid #eee', display: 'flex', justifyContent: 'center', gap: '10px', background: '#f8f9fa' }}>
        <span style={{ fontSize: '12px', alignSelf: 'center' }}>Talk to:</span>
        <button 
          onClick={() => setChatMode("AI")}
          style={{ 
            backgroundColor: chatMode === "AI" ? '#28a745' : '#e2e6ea', 
            color: chatMode === "AI" ? 'white' : 'black',
            border: 'none', borderRadius: '4px', padding: '2px 8px', cursor: 'pointer', fontSize: '12px'
          }}
        >
          AI Bot
        </button>
        <button 
          onClick={() => setChatMode("ADMIN")}
          style={{ 
            backgroundColor: chatMode === "ADMIN" ? '#007bff' : '#e2e6ea', 
            color: chatMode === "ADMIN" ? 'white' : 'black',
            border: 'none', borderRadius: '4px', padding: '2px 8px', cursor: 'pointer', fontSize: '12px'
          }}
        >
          Human Admin
        </button>
      </div>

      <div style={{ flex: 1, padding: '10px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '5px' }}>
        {messages.map((msg, idx) => {
          const isMe = msg.sender === 'Me';
          const isSystem = msg.sender === 'System';
          const isAlert = msg.text && msg.text.startsWith("⚠️");
          
          return (
            <div key={idx} style={{ 
              alignSelf: isSystem ? 'center' : (isMe ? 'flex-end' : 'flex-start'),
              backgroundColor: isSystem ? 'transparent' : (isMe ? '#dcf8c6' : (isAlert ? '#ffebee' : '#f1f0f0')), // Light red background for alerts
              color: isAlert ? '#d32f2f' : (isSystem ? '#888' : 'black'),
              padding: '5px 10px',
              borderRadius: '10px',
              maxWidth: '80%',
              fontSize: isSystem ? '10px' : '14px',
              border: isAlert ? '1px solid #ffcdd2' : 'none'
            }}>
              <strong>{msg.sender !== 'Me' && msg.sender !== 'System' ? '' : ''}</strong> {msg.text}
            </div>
          );
        })}
        <div ref={messagesEndRef} />
      </div>

      <div style={{ padding: '10px', borderTop: '1px solid #eee', display: 'flex', flexDirection: 'column' }}>
        <div style={{ display: 'flex' }}>
          <input 
            type="text" 
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
            placeholder={!isConnected ? (hasToken ? "Not connected yet..." : "Login to enable live chat") : (chatMode === "AI" ? "Ask the bot..." : "Type to admin...")}
            style={{ flex: 1, marginRight: '5px', padding: '5px' }}
          />
          <button onClick={sendMessage} disabled={!isConnected || !inputValue.trim()}>Send</button>
        </div>
        {!isConnected && <div style={{ fontSize: '12px', color: '#888', marginTop: '6px' }}>{hasToken ? 'Connecting to chat...' : 'Please log in to use live chat.'}</div>}
      </div>
    </div>
  );
};

export default ChatWidget;