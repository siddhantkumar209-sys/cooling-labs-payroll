import React, { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { toast } from 'sonner';
import { SignIn, User, Lock } from '@phosphor-icons/react';

export default function LoginPage() {
  const { user, login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  if (user) {
    return <Navigate to="/company-dashboard" replace />;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login(email, password);
      toast.success('Login successful!');
      navigate('/company-dashboard', { replace: true });
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#F7F8F9] p-4" data-testid="login-page">
      <div className="w-full max-w-md">
        <div className="bg-white rounded-md border border-[#E2E8F0] p-8 shadow-sm">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold tracking-tight text-[#0A192F] mb-2" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="login-heading">
              Payroll System
            </h1>
            <p className="text-[#4B5563] text-sm">Labour Management System</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6" data-testid="login-form">
            <div className="space-y-2">
              <Label htmlFor="email" className="text-[#0B0C10] font-medium">Email</Label>
              <div className="relative">
                <User className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#4B5563]" size={20} weight="duotone" />
                <Input
                  id="email"
                  type="email"
                  placeholder="admin@payroll.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  className="pl-10 border-[#E2E8F0] focus:ring-[#0A192F]"
                  data-testid="login-email-input"
                />
              </div>
            </div>

            <div className="space-y-2">
              <Label htmlFor="password" className="text-[#0B0C10] font-medium">Password</Label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#4B5563]" size={20} weight="duotone" />
                <Input
                  id="password"
                  type="password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  className="pl-10 border-[#E2E8F0] focus:ring-[#0A192F]"
                  data-testid="login-password-input"
                />
              </div>
            </div>

            <Button
              type="submit"
              disabled={loading}
              className="w-full bg-[#0A192F] hover:bg-[#112240] text-white transition-colors rounded-md"
              data-testid="login-submit-button"
            >
              {loading ? (
                <span>Logging in...</span>
              ) : (
                <span className="flex items-center justify-center gap-2">
                  <SignIn size={20} weight="bold" />
                  Login
                </span>
              )}
            </Button>
          </form>

          <div className="mt-4 text-center text-sm text-[#4B5563]">
            <p>
              New company?{' '}
              <button
                type="button"
                onClick={() => navigate('/signup')}
                className="font-semibold text-[#FF5A00] hover:underline"
                data-testid="login-signup-link"
              >
                Start your free trial
              </button>
            </p>
          </div>

          <div className="mt-6 text-center text-sm text-[#4B5563]">
            <p>Default credentials: <span className="font-semibold text-[#0B0C10]">admin@payroll.com</span> / <span className="font-semibold text-[#0B0C10]">admin123</span></p>
          </div>
        </div>
      </div>
    </div>
  );
}
