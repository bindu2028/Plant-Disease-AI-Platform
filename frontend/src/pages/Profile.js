import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { toast } from 'react-toastify';
import { FiUser, FiMail, FiSave } from 'react-icons/fi';
import './Profile.css';

function Profile() {
  const { user, updateProfile, logout } = useAuth();
  const [username, setUsername] = useState(user?.username || '');
  const [email, setEmail] = useState(user?.email || '');
  const [loading, setLoading] = useState(false);

  const handleSave = async (e) => {
    e.preventDefault();
    if (!username || !email) {
      toast.error('Please fill in all fields');
      return;
    }
    setLoading(true);
    try {
      await updateProfile({ username, email });
      toast.success('Profile updated!');
    } catch (err) {
      toast.error(err.response?.data?.message || 'Update failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="profile-page fade-in">
      <div className="profile-card card">
        {/* Avatar */}
        <div className="profile-avatar-section">
          <div className="profile-avatar">
            {user?.username?.charAt(0)?.toUpperCase() || 'U'}
          </div>
          <h2 className="profile-name">{user?.username}</h2>
          <p className="profile-email">{user?.email}</p>
        </div>

        {/* Edit form */}
        <form className="profile-form" onSubmit={handleSave}>
          <div className="form-group">
            <label className="form-label">Username</label>
            <div className="input-icon-wrapper">
              <FiUser className="input-icon" />
              <input
                type="text"
                className="form-input input-with-icon"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Email</label>
            <div className="input-icon-wrapper">
              <FiMail className="input-icon" />
              <input
                type="email"
                className="form-input input-with-icon"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            <FiSave /> {loading ? 'Saving...' : 'Save Changes'}
          </button>
        </form>

        {/* Danger zone */}
        <div className="profile-danger">
          <h4>Session</h4>
          <button className="btn btn-danger btn-sm" onClick={logout}>
            Sign Out
          </button>
        </div>
      </div>
    </div>
  );
}

export default Profile;
