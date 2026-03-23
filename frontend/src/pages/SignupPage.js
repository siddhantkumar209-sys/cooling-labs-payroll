import React, { useState } from 'react';
import { Navigate, useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { toast } from 'sonner';
import { Building, User, ArrowRight } from '@phosphor-icons/react';

export default function SignupPage() {
  const navigate = useNavigate();
  const { user, setSession } = useAuth();
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    company_name: '',
    company_email: '',
    admin_name: '',
    admin_email: '',
    admin_password: '',
  });

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  if (user) {
    return <Navigate to="/company-dashboard" replace />;
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch(`${process.env.REACT_APP_BACKEND_URL}/api/auth/signup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Signup failed');
      }

      setSession(data);

      toast.success('🎉 Company created successfully! Starting your 7-day free trial...');
      
      setTimeout(() => {
        navigate('/company-dashboard', { replace: true });
      }, 1500);

    } catch (error) {
      toast.error(error.message || 'Failed to create company');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#0A192F] via-[#102648] to-[#1B3A5B] p-4" data-testid="signup-page">
      <div className="w-full max-w-2xl">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="signup-heading">
            Start Your Free Trial
          </h1>
          <p className="text-gray-300 text-lg" data-testid="signup-subheading">
            Create your company account and get 7 days free access to all features
          </p>
        </div>

        <Card className="border-[#E2E8F0] shadow-xl">
          <CardHeader className="border-b border-[#E2E8F0]">
            <CardTitle className="text-2xl text-[#0A192F]">Company Signup</CardTitle>
            <CardDescription>Fill in your company and admin details to get started</CardDescription>
          </CardHeader>
          <CardContent className="p-6">
            <form onSubmit={handleSubmit} className="space-y-6" data-testid="signup-form">
              <div className="space-y-4">
                <h3 className="font-semibold text-[#0A192F] flex items-center gap-2">
                  <Building size={20} weight="duotone" />
                  Company Information
                </h3>
                
                <div className="space-y-2">
                  <Label htmlFor="company_name">Company Name *</Label>
                  <Input
                    id="company_name"
                    name="company_name"
                    placeholder="ABC Construction Pvt Ltd"
                    value={formData.company_name}
                    onChange={handleChange}
                    required
                    className="border-[#E2E8F0]"
                    data-testid="company-name-input"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="company_email">Company Email *</Label>
                  <Input
                    id="company_email"
                    name="company_email"
                    type="email"
                    placeholder="contact@company.com"
                    value={formData.company_email}
                    onChange={handleChange}
                    required
                    className="border-[#E2E8F0]"
                    data-testid="company-email-input"
                  />
                </div>
              </div>

              <div className="space-y-4 pt-4 border-t border-[#E2E8F0]">
                <h3 className="font-semibold text-[#0A192F] flex items-center gap-2">
                  <User size={20} weight="duotone" />
                  Admin User Details
                </h3>

                <div className="space-y-2">
                  <Label htmlFor="admin_name">Full Name *</Label>
                  <Input
                    id="admin_name"
                    name="admin_name"
                    placeholder="John Doe"
                    value={formData.admin_name}
                    onChange={handleChange}
                    required
                    className="border-[#E2E8F0]"
                    data-testid="admin-name-input"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="admin_email">Admin Email *</Label>
                  <Input
                    id="admin_email"
                    name="admin_email"
                    type="email"
                    placeholder="admin@company.com"
                    value={formData.admin_email}
                    onChange={handleChange}
                    required
                    className="border-[#E2E8F0]"
                    data-testid="admin-email-input"
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="admin_password">Password *</Label>
                  <Input
                    id="admin_password"
                    name="admin_password"
                    type="password"
                    placeholder="Choose a strong password"
                    value={formData.admin_password}
                    onChange={handleChange}
                    required
                    minLength={6}
                    className="border-[#E2E8F0]"
                    data-testid="admin-password-input"
                  />
                </div>
              </div>

              <div className="bg-[#F7F8F9] p-4 rounded-md border border-[#E2E8F0]" data-testid="signup-trial-benefits">
                <p className="font-semibold text-[#0A192F] mb-2">What you get with 7-day free trial:</p>
                <ul className="space-y-1 text-sm text-[#4B5563]">
                  <li>✓ Up to 5 employees</li>
                  <li>✓ Unlimited attendance tracking</li>
                  <li>✓ Automated payroll generation</li>
                  <li>✓ WhatsApp attendance integration</li>
                  <li>✓ Full access to all features</li>
                </ul>
              </div>

              <Button
                type="submit"
                disabled={loading}
                className="w-full bg-[#FF5A00] hover:bg-[#E65100] text-white text-lg py-6"
                data-testid="signup-submit-button"
              >
                {loading ? (
                  <span>Creating your account...</span>
                ) : (
                  <span className="flex items-center justify-center gap-2">
                    Create Company & Start Trial
                    <ArrowRight size={20} weight="bold" />
                  </span>
                )}
              </Button>
            </form>

            <div className="mt-6 text-center text-sm text-[#4B5563]">
              Already have an account?{' '}
              <Link to="/login" className="text-[#FF5A00] hover:underline font-semibold" data-testid="signup-login-link">
                Login here
              </Link>
            </div>
          </CardContent>
        </Card>

        <p className="text-center text-gray-400 text-sm mt-6" data-testid="signup-footer-note">
          No credit card required • Cancel anytime • Secure & encrypted
        </p>
      </div>
    </div>
  );
}
