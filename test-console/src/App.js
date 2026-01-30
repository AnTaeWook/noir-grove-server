import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';

const API_BASE = 'http://localhost:8000';

function App() {
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState('auth');
  const [results, setResults] = useState({});

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchCurrentUser();
    }
  }, [token]);

  const fetchCurrentUser = async () => {
    try {
      const response = await axios.get(`${API_BASE}/users/me`);
      setUser(response.data);
    } catch (error) {
      console.error('Failed to fetch user:', error);
      setToken(null);
      localStorage.removeItem('token');
    }
  };

  const login = async (email, password) => {
    try {
      const response = await axios.post(`${API_BASE}/auth/login`, {
        email,
        password
      });
      const newToken = response.data.access_token;
      setToken(newToken);
      localStorage.setItem('token', newToken);
      axios.defaults.headers.common['Authorization'] = `Bearer ${newToken}`;
      setResults({...results, login: response.data});
    } catch (error) {
      setResults({...results, login: error.response?.data || error.message});
    }
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('token');
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>🎨 Noir Grove Test Console</h1>
        {user && (
          <div className="user-info">
            <span>Logged in as: {user.username} ({user.name})</span>
            <button onClick={logout}>Logout</button>
          </div>
        )}
      </header>

      <nav className="tabs">
        <button 
          className={activeTab === 'auth' ? 'active' : ''} 
          onClick={() => setActiveTab('auth')}
        >
          Authentication
        </button>
        <button 
          className={activeTab === 'posts' ? 'active' : ''} 
          onClick={() => setActiveTab('posts')}
        >
          Posts
        </button>
        <button 
          className={activeTab === 'messages' ? 'active' : ''} 
          onClick={() => setActiveTab('messages')}
        >
          Messages
        </button>
        <button 
          className={activeTab === 'artists' ? 'active' : ''} 
          onClick={() => setActiveTab('artists')}
        >
          Artists
        </button>
      </nav>

      <main className="content">
        {activeTab === 'auth' && <AuthTab login={login} results={results} setResults={setResults} />}
        {activeTab === 'posts' && <PostsTab results={results} setResults={setResults} />}
        {activeTab === 'social' && <SocialTab results={results} setResults={setResults} />}
        {activeTab === 'messages' && <MessagesTab results={results} setResults={setResults} />}
        {activeTab === 'artists' && <ArtistsTab results={results} setResults={setResults} />}
      </main>
    </div>
  );
}

function AuthTab({ login, results, setResults }) {
  const [email, setEmail] = useState('test@example.com');
  const [password, setPassword] = useState('password123');

  const register = async () => {
    try {
      const response = await axios.post(`${API_BASE}/auth/register`, {
        email,
        password,
        username: 'testuser' + Date.now(),
        name: 'Test User',
        user_type: 'regular'
      });
      setResults({...results, register: response.data});
    } catch (error) {
      setResults({...results, register: error.response?.data || error.message});
    }
  };

  return (
    <div className="tab-content">
      <h2>Authentication Tests</h2>
      
      <div className="test-section">
        <h3>Login/Register</h3>
        <input 
          type="email" 
          placeholder="Email" 
          value={email} 
          onChange={(e) => setEmail(e.target.value)} 
        />
        <input 
          type="password" 
          placeholder="Password" 
          value={password} 
          onChange={(e) => setPassword(e.target.value)} 
        />
        <button onClick={() => login(email, password)}>Login</button>
        <button onClick={register}>Register</button>
      </div>

      <div className="results">
        <h3>Results</h3>
        <pre>{JSON.stringify(results, null, 2)}</pre>
      </div>
    </div>
  );
}

function PostsTab({ results, setResults }) {
  const [caption, setCaption] = useState('Test post from console');
  const [postId, setPostId] = useState('');

  const createPost = async () => {
    try {
      const formData = new FormData();
      formData.append('caption', caption);
      
      const response = await axios.post(`${API_BASE}/posts`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setResults({...results, createPost: response.data});
    } catch (error) {
      setResults({...results, createPost: error.response?.data || error.message});
    }
  };

  const getFeed = async () => {
    try {
      const response = await axios.get(`${API_BASE}/posts/feed`);
      setResults({...results, feed: response.data});
    } catch (error) {
      setResults({...results, feed: error.response?.data || error.message});
    }
  };

  const getPost = async () => {
    if (!postId) return;
    try {
      const response = await axios.get(`${API_BASE}/posts/${postId}`);
      setResults({...results, getPost: response.data});
    } catch (error) {
      setResults({...results, getPost: error.response?.data || error.message});
    }
  };

  return (
    <div className="tab-content">
      <h2>Posts Tests</h2>
      
      <div className="test-section">
        <h3>Create Post</h3>
        <input 
          type="text" 
          placeholder="Caption" 
          value={caption} 
          onChange={(e) => setCaption(e.target.value)} 
        />
        <button onClick={createPost}>Create Post</button>
      </div>

      <div className="test-section">
        <h3>Get Posts</h3>
        <button onClick={getFeed}>Get Feed</button>
        <input 
          type="number" 
          placeholder="Post ID" 
          value={postId} 
          onChange={(e) => setPostId(e.target.value)} 
        />
        <button onClick={getPost}>Get Post</button>
      </div>

      <div className="results">
        <h3>Results</h3>
        <pre>{JSON.stringify(results, null, 2)}</pre>
      </div>
    </div>
  );
}

function SocialTab({ results, setResults }) {
  const [followingId, setFollowingId] = useState('');
  const [postId, setPostId] = useState('');
  const [commentContent, setCommentContent] = useState('Great post!');
  const [commentId, setCommentId] = useState('');

  const followUser = async () => {
    if (!followingId) return;
    try {
      const response = await axios.post(`${API_BASE}/social/follow`, {
        following_id: parseInt(followingId)
      });
      setResults({...results, follow: response.data});
    } catch (error) {
      setResults({...results, follow: error.response?.data || error.message});
    }
  };

  const unfollowUser = async () => {
    if (!followingId) return;
    try {
      const response = await axios.delete(`${API_BASE}/social/follow/${followingId}`);
      setResults({...results, unfollow: response.data});
    } catch (error) {
      setResults({...results, unfollow: error.response?.data || error.message});
    }
  };

  const likePost = async () => {
    if (!postId) return;
    try {
      const response = await axios.post(`${API_BASE}/social/posts/${postId}/like`);
      setResults({...results, like: response.data});
    } catch (error) {
      setResults({...results, like: error.response?.data || error.message});
    }
  };

  const favoritePost = async () => {
    if (!postId) return;
    try {
      const response = await axios.post(`${API_BASE}/social/posts/${postId}/favorite`);
      setResults({...results, favorite: response.data});
    } catch (error) {
      setResults({...results, favorite: error.response?.data || error.message});
    }
  };

  const createComment = async () => {
    if (!postId || !commentContent) return;
    try {
      const response = await axios.post(`${API_BASE}/social/posts/${postId}/comments`, {
        content: commentContent
      });
      setResults({...results, createComment: response.data});
    } catch (error) {
      setResults({...results, createComment: error.response?.data || error.message});
    }
  };

  const getComments = async () => {
    if (!postId) return;
    try {
      const response = await axios.get(`${API_BASE}/social/posts/${postId}/comments`);
      setResults({...results, getComments: response.data});
    } catch (error) {
      setResults({...results, getComments: error.response?.data || error.message});
    }
  };

  const deleteComment = async () => {
    if (!commentId) return;
    try {
      const response = await axios.delete(`${API_BASE}/social/comments/${commentId}`);
      setResults({...results, deleteComment: response.data});
    } catch (error) {
      setResults({...results, deleteComment: error.response?.data || error.message});
    }
  };

  const getFavorites = async () => {
    try {
      const response = await axios.get(`${API_BASE}/social/favorites`);
      setResults({...results, favorites: response.data});
    } catch (error) {
      setResults({...results, favorites: error.response?.data || error.message});
    }
  };

  return (
    <div className="tab-content">
      <h2>Social Interactions Tests</h2>
      
      <div className="test-section">
        <h3>Follow System</h3>
        <input 
          type="number" 
          placeholder="User ID to follow" 
          value={followingId} 
          onChange={(e) => setFollowingId(e.target.value)} 
        />
        <button onClick={followUser}>Follow</button>
        <button onClick={unfollowUser}>Unfollow</button>
      </div>

      <div className="test-section">
        <h3>Like & Favorite</h3>
        <input 
          type="number" 
          placeholder="Post ID" 
          value={postId} 
          onChange={(e) => setPostId(e.target.value)} 
        />
        <button onClick={likePost}>Toggle Like</button>
        <button onClick={favoritePost}>Toggle Favorite</button>
        <button onClick={getFavorites}>Get My Favorites</button>
      </div>

      <div className="test-section">
        <h3>Comments</h3>
        <input 
          type="number" 
          placeholder="Post ID" 
          value={postId} 
          onChange={(e) => setPostId(e.target.value)} 
        />
        <input 
          type="text" 
          placeholder="Comment content" 
          value={commentContent} 
          onChange={(e) => setCommentContent(e.target.value)} 
        />
        <button onClick={createComment}>Create Comment</button>
        <button onClick={getComments}>Get Comments</button>
        
        <input 
          type="number" 
          placeholder="Comment ID to delete" 
          value={commentId} 
          onChange={(e) => setCommentId(e.target.value)} 
        />
        <button onClick={deleteComment}>Delete Comment</button>
      </div>

      <div className="results">
        <h3>Results</h3>
        <pre>{JSON.stringify(results, null, 2)}</pre>
      </div>
    </div>
  );
}

export default App;

function MessagesTab({ results, setResults }) {
  const [receiverId, setReceiverId] = useState('');
  const [messageContent, setMessageContent] = useState('Hello!');
  const [conversationUserId, setConversationUserId] = useState('');

  const sendMessage = async () => {
    if (!receiverId || !messageContent) return;
    try {
      const formData = new FormData();
      formData.append('receiver_id', receiverId);
      formData.append('content', messageContent);
      
      const response = await axios.post(`${API_BASE}/messages/send`, formData);
      setResults({...results, sendMessage: response.data});
    } catch (error) {
      setResults({...results, sendMessage: error.response?.data || error.message});
    }
  };

  const getConversations = async () => {
    try {
      const response = await axios.get(`${API_BASE}/messages/conversations`);
      setResults({...results, conversations: response.data});
    } catch (error) {
      setResults({...results, conversations: error.response?.data || error.message});
    }
  };

  const getMessages = async () => {
    if (!conversationUserId) return;
    try {
      const response = await axios.get(`${API_BASE}/messages/conversations/${conversationUserId}`);
      setResults({...results, messages: response.data});
    } catch (error) {
      setResults({...results, messages: error.response?.data || error.message});
    }
  };

  return (
    <div className="tab-content">
      <h2>Messages Tests</h2>
      
      <div className="test-section">
        <h3>Send Message</h3>
        <input 
          type="number" 
          placeholder="Receiver User ID" 
          value={receiverId} 
          onChange={(e) => setReceiverId(e.target.value)} 
        />
        <input 
          type="text" 
          placeholder="Message content" 
          value={messageContent} 
          onChange={(e) => setMessageContent(e.target.value)} 
        />
        <button onClick={sendMessage}>Send Message</button>
      </div>

      <div className="test-section">
        <h3>Get Conversations & Messages</h3>
        <button onClick={getConversations}>Get My Conversations</button>
        <input 
          type="number" 
          placeholder="User ID for conversation" 
          value={conversationUserId} 
          onChange={(e) => setConversationUserId(e.target.value)} 
        />
        <button onClick={getMessages}>Get Messages</button>
      </div>

      <div className="results">
        <h3>Results</h3>
        <pre>{JSON.stringify(results, null, 2)}</pre>
      </div>
    </div>
  );
}

function ArtistsTab({ results, setResults }) {
  const [artistId, setArtistId] = useState('');
  const [eventTitle, setEventTitle] = useState('Solo Exhibition');
  const [eventType, setEventType] = useState('exhibition');
  const [eventDate, setEventDate] = useState('2024-12-01');
  const [timelineId, setTimelineId] = useState('');

  const getGallery = async () => {
    if (!artistId) return;
    try {
      const response = await axios.get(`${API_BASE}/artists/${artistId}/gallery`);
      setResults({...results, gallery: response.data});
    } catch (error) {
      setResults({...results, gallery: error.response?.data || error.message});
    }
  };

  const getTimeline = async () => {
    if (!artistId) return;
    try {
      const response = await axios.get(`${API_BASE}/artists/${artistId}/timeline`);
      setResults({...results, timeline: response.data});
    } catch (error) {
      setResults({...results, timeline: error.response?.data || error.message});
    }
  };

  const createTimelineEvent = async () => {
    if (!eventTitle) return;
    try {
      const response = await axios.post(`${API_BASE}/artists/timeline`, {
        event_type: eventType,
        title: eventTitle,
        event_date: new Date(eventDate).toISOString()
      });
      setResults({...results, createEvent: response.data});
    } catch (error) {
      setResults({...results, createEvent: error.response?.data || error.message});
    }
  };

  const deleteTimelineEvent = async () => {
    if (!timelineId) return;
    try {
      const response = await axios.delete(`${API_BASE}/artists/timeline/${timelineId}`);
      setResults({...results, deleteEvent: response.data});
    } catch (error) {
      setResults({...results, deleteEvent: error.response?.data || error.message});
    }
  };

  return (
    <div className="tab-content">
      <h2>Artist Features Tests</h2>
      
      <div className="test-section">
        <h3>Artist Gallery & Timeline</h3>
        <input 
          type="number" 
          placeholder="Artist User ID" 
          value={artistId} 
          onChange={(e) => setArtistId(e.target.value)} 
        />
        <button onClick={getGallery}>Get Gallery</button>
        <button onClick={getTimeline}>Get Timeline</button>
      </div>

      <div className="test-section">
        <h3>Timeline Management</h3>
        <input 
          type="text" 
          placeholder="Event title" 
          value={eventTitle} 
          onChange={(e) => setEventTitle(e.target.value)} 
        />
        <select value={eventType} onChange={(e) => setEventType(e.target.value)}>
          <option value="exhibition">Exhibition</option>
          <option value="award">Award</option>
          <option value="education">Education</option>
          <option value="other">Other</option>
        </select>
        <input 
          type="date" 
          value={eventDate} 
          onChange={(e) => setEventDate(e.target.value)} 
        />
        <button onClick={createTimelineEvent}>Create Event</button>
        
        <input 
          type="number" 
          placeholder="Timeline ID to delete" 
          value={timelineId} 
          onChange={(e) => setTimelineId(e.target.value)} 
        />
        <button onClick={deleteTimelineEvent}>Delete Event</button>
      </div>

      <div className="results">
        <h3>Results</h3>
        <pre>{JSON.stringify(results, null, 2)}</pre>
      </div>
    </div>
  );
}
