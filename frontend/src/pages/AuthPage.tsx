import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Database, Lock, LogIn, Mail, UserPlus, User as UserIcon } from 'lucide-react';
import { authService } from '../services/authService';

type Mode = 'login' | 'signup';

export const AuthPage: React.FC = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const initialMode: Mode = location.pathname === '/signup' ? 'signup' : 'login';
  const [mode, setMode] = useState<Mode>(initialMode);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (mode === 'signup') {
        await authService.signup(name.trim(), email.trim(), password);
      } else {
        await authService.login(email.trim(), password);
      }
      navigate('/dashboard');
    } catch (err: any) {
      setError(err?.message || 'Authentication failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-4rem)] bg-dark-950 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md bg-dark-900 border border-dark-800 rounded-2xl shadow-2xl p-6 sm:p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded-lg bg-brand-500/15 border border-brand-500/30 flex items-center justify-center">
            <Database className="w-5 h-5 text-brand-400" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-white">SQLForge Account</h1>
            <p className="text-sm text-dark-400">Track progress, streaks, and solved questions.</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-2 mb-6 bg-dark-950 p-1 rounded-lg border border-dark-800">
          <button
            onClick={() => setMode('login')}
            className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${mode === 'login' ? 'bg-dark-800 text-white' : 'text-dark-400 hover:text-white'}`}
          >
            Log in
          </button>
          <button
            onClick={() => setMode('signup')}
            className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${mode === 'signup' ? 'bg-dark-800 text-white' : 'text-dark-400 hover:text-white'}`}
          >
            Sign up
          </button>
        </div>

        <form onSubmit={submit} className="space-y-4">
          {mode === 'signup' && (
            <label className="block">
              <span className="text-xs font-medium text-dark-300 mb-1.5 block">Name</span>
              <div className="relative">
                <UserIcon className="w-4 h-4 text-dark-500 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                  minLength={2}
                  className="w-full bg-dark-950 border border-dark-700 rounded-lg pl-9 pr-3 py-2.5 text-sm text-white focus:outline-none focus:border-brand-500"
                  placeholder="Your name"
                />
              </div>
            </label>
          )}

          <label className="block">
            <span className="text-xs font-medium text-dark-300 mb-1.5 block">Email</span>
            <div className="relative">
              <Mail className="w-4 h-4 text-dark-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full bg-dark-950 border border-dark-700 rounded-lg pl-9 pr-3 py-2.5 text-sm text-white focus:outline-none focus:border-brand-500"
                placeholder="you@example.com"
              />
            </div>
          </label>

          <label className="block">
            <span className="text-xs font-medium text-dark-300 mb-1.5 block">Password</span>
            <div className="relative">
              <Lock className="w-4 h-4 text-dark-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={8}
                className="w-full bg-dark-950 border border-dark-700 rounded-lg pl-9 pr-3 py-2.5 text-sm text-white focus:outline-none focus:border-brand-500"
                placeholder="At least 8 characters"
              />
            </div>
          </label>

          {error && <div className="text-sm text-rose-400 bg-rose-500/10 border border-rose-500/20 rounded-lg px-3 py-2">{error}</div>}

          <button
            type="submit"
            disabled={loading}
            className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-brand-500 hover:bg-brand-400 disabled:opacity-60 text-dark-950 font-semibold text-sm transition-colors"
          >
            {mode === 'signup' ? <UserPlus className="w-4 h-4" /> : <LogIn className="w-4 h-4" />}
            {loading ? 'Please wait...' : mode === 'signup' ? 'Create account' : 'Log in'}
          </button>
        </form>

        <p className="text-xs text-dark-500 mt-6 text-center">
          By continuing, your progress and streaks will be stored in PostgreSQL. SQL practice queries still run in isolated SQLite sandboxes.
        </p>
        <div className="text-center mt-3">
          <Link to="/" className="text-xs text-brand-400 hover:text-brand-300">Back to home</Link>
        </div>
      </div>
    </div>
  );
};

export default AuthPage;