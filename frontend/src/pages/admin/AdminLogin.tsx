import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Eye, EyeOff, ShieldAlert, ArrowRight, Lock } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { ADMIN_DASHBOARD_PATH } from '../../config/adminRoute';
import { Button } from '../../components/Button';
import './admin.css';

export const AdminLogin: React.FC = () => {
  const { login, isAuthenticated, isLoading: authLoading } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // If already authenticated, redirect straight to dashboard
  useEffect(() => {
    if (!authLoading && isAuthenticated) {
      navigate(ADMIN_DASHBOARD_PATH, { replace: true });
    }
  }, [isAuthenticated, authLoading, navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);

    // Client-side validation
    if (!username.trim() || !password) {
      setErrorMessage('Username and password are required.');
      return;
    }

    setIsSubmitting(true);

    try {
      const result = await login(username.trim(), password);

      if (result.success) {
        navigate(ADMIN_DASHBOARD_PATH, { replace: true });
      } else {
        // Enforce exact requirement: "Wrong username or password."
        setErrorMessage(result.error || 'Wrong username or password.');
      }
    } catch {
      setErrorMessage('Wrong username or password.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="admin-login-wrapper">
      <div className="admin-login-aura" aria-hidden="true" />

      <motion.div
        className="admin-login-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
      >
        <div className="admin-card-header">
          <div className="admin-brand-tag">
            <Lock size={12} />
            <span>ADMIN CONSOLE</span>
          </div>
          <h1 className="admin-title">Sign In</h1>
          <p className="admin-subtitle">Enter your credentials to access the portfolio CMS</p>
        </div>

        {errorMessage && (
          <div className="admin-error-banner" role="alert">
            <ShieldAlert size={18} />
            <span>{errorMessage}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="admin-form" noValidate>
          <div className="admin-form-group">
            <label htmlFor="admin-username" className="admin-label">
              Username
            </label>
            <input
              id="admin-username"
              type="text"
              autoComplete="username"
              required
              disabled={isSubmitting}
              value={username}
              onChange={(e) => {
                setUsername(e.target.value);
                if (errorMessage) setErrorMessage(null);
              }}
              placeholder="Enter username"
              className="admin-input"
            />
          </div>

          <div className="admin-form-group">
            <label htmlFor="admin-password" className="admin-label">
              Password
            </label>
            <div className="admin-input-wrapper">
              <input
                id="admin-password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                required
                disabled={isSubmitting}
                value={password}
                onChange={(e) => {
                  setPassword(e.target.value);
                  if (errorMessage) setErrorMessage(null);
                }}
                placeholder="Enter password"
                className="admin-input"
              />
              <button
                type="button"
                className="password-toggle-btn"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </div>

          <Button
            type="submit"
            disabled={isSubmitting}
            variant="primary"
            className="admin-submit-btn"
            icon={!isSubmitting ? <ArrowRight size={16} /> : undefined}
          >
            {isSubmitting ? 'Authenticating...' : 'Sign In'}
          </Button>
        </form>
      </motion.div>
    </div>
  );
};

export default AdminLogin;
