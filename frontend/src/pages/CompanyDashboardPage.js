import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../utils/api';
import { formatCurrency, formatDate } from '../utils/helpers';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import {
  ArrowRight,
  Buildings,
  CalendarCheck,
  ChartLine,
  Clock,
  CurrencyInr,
  MapPin,
  ShieldCheck,
  Users,
  WarningCircle,
} from '@phosphor-icons/react';

const getPlanColor = (plan) => {
  const normalizedPlan = String(plan || '').toUpperCase();
  const colors = {
    FREE: 'bg-gray-500',
    BASIC: 'bg-blue-500',
    PROFESSIONAL: 'bg-indigo-500',
    ENTERPRISE: 'bg-orange-500',
  };

  return colors[normalizedPlan] || 'bg-gray-500';
};

export default function CompanyDashboardPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [subscription, setSubscription] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [subscriptionResponse, statsResponse] = await Promise.all([
          api.get('/subscription/status'),
          api.get('/dashboard/stats'),
        ]);

        setSubscription(subscriptionResponse.data);
        setStats(statsResponse.data);
      } catch (error) {
        console.error('Error fetching company dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return <div className="py-12 text-center" data-testid="company-dashboard-loading">Loading...</div>;
  }

  const employeeCount = stats?.total_active_employees || 0;
  const employeeLimit = subscription?.max_employees || 0;
  const daysLeft = subscription?.trial_end_date
    ? Math.max(0, Math.ceil((new Date(subscription.trial_end_date) - new Date()) / (1000 * 60 * 60 * 24)))
    : 0;
  const usagePercent = employeeLimit && employeeLimit < 9999
    ? Math.min(100, Math.round((employeeCount / employeeLimit) * 100))
    : 0;
  const showTrialBanner = subscription?.subscription_status === 'trial' && daysLeft > 0;
  const showExpiredBanner = subscription?.subscription_status === 'trial' && daysLeft === 0;

  return (
    <div className="space-y-6" data-testid="company-dashboard">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="company-dashboard-heading">
            Welcome back, {user?.full_name}! 👋
          </h1>
          <p className="mt-1 text-[#4B5563]" data-testid="company-dashboard-company-name">
            {subscription?.company_name || user?.company_name}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Badge className={`${getPlanColor(subscription?.plan)} px-4 py-2 text-white`} data-testid="company-dashboard-plan-badge">
            {subscription?.plan} Plan
          </Badge>
          <Badge variant="outline" className="border-[#D6DBE1] px-4 py-2 text-[#0A192F]" data-testid="company-dashboard-status-badge">
            {subscription?.subscription_status || 'unknown'}
          </Badge>
        </div>
      </div>

      {showTrialBanner && (
        <div className="flex flex-col gap-3 rounded-lg bg-gradient-to-r from-[#FF5A00] to-[#FF8A00] p-4 text-white lg:flex-row lg:items-center lg:justify-between" data-testid="company-dashboard-trial-banner">
          <div className="flex items-center gap-3">
            <Clock size={24} weight="bold" />
            <div>
              <p className="font-semibold">Trial active - {daysLeft} days remaining</p>
              <p className="text-sm opacity-90">Upgrade anytime to avoid interruption after the trial ends.</p>
            </div>
          </div>
          <Button className="bg-white text-[#FF5A00] hover:bg-gray-100" onClick={() => navigate('/billing')} data-testid="company-dashboard-upgrade-now-button">
            Upgrade now
          </Button>
        </div>
      )}

      {showExpiredBanner && (
        <div className="flex flex-col gap-3 rounded-lg bg-red-500 p-4 text-white lg:flex-row lg:items-center lg:justify-between" data-testid="company-dashboard-expired-banner">
          <div>
            <p className="font-semibold">Trial expired</p>
            <p className="text-sm">Upgrade to a paid plan to continue using the system.</p>
          </div>
          <Button className="bg-white text-red-500 hover:bg-gray-100" onClick={() => navigate('/billing')} data-testid="company-dashboard-expired-upgrade-button">
            Upgrade now
          </Button>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="border-[#E2E8F0] hover:shadow-md transition-shadow" data-testid="company-dashboard-employee-usage-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-[#4B5563]">Active Employees</p>
                <p className="mt-1 text-3xl font-bold text-[#0A192F]">{employeeCount}</p>
                <p className="mt-1 text-xs text-[#4B5563]" data-testid="company-dashboard-employee-limit">
                  / {employeeLimit >= 9999 ? 'Unlimited' : employeeLimit} limit
                </p>
              </div>
              <div className="rounded-lg bg-[#FF5A00]/10 p-3">
                <Users size={28} weight="duotone" className="text-[#FF5A00]" />
              </div>
            </div>
            {employeeLimit > 0 && employeeLimit < 9999 && (
              <div className="mt-4" data-testid="company-dashboard-usage-progress">
                <div className="mb-2 flex items-center justify-between text-xs text-[#4B5563]">
                  <span>Usage</span>
                  <span>{usagePercent}%</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-[#E2E8F0]">
                  <div className="h-full rounded-full bg-[#FF5A00] transition-[width] duration-300" style={{ width: `${usagePercent}%` }} />
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        <Card className="border-[#E2E8F0] hover:shadow-md transition-shadow" data-testid="company-dashboard-sites-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-[#4B5563]">Total Sites</p>
                <p className="mt-1 text-3xl font-bold text-[#0A192F]">{stats?.total_sites || 0}</p>
                <p className="mt-1 text-xs text-[#2E7D32]">Active locations</p>
              </div>
              <div className="rounded-lg bg-[#2E7D32]/10 p-3">
                <MapPin size={28} weight="duotone" className="text-[#2E7D32]" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="border-[#E2E8F0] hover:shadow-md transition-shadow" data-testid="company-dashboard-subscription-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-[#4B5563]">Subscription Status</p>
                <p className="mt-1 text-2xl font-bold capitalize text-[#0A192F]" data-testid="company-dashboard-subscription-status">
                  {subscription?.subscription_status || 'unknown'}
                </p>
                <p className="mt-1 text-xs text-[#4B5563]" data-testid="company-dashboard-trial-expiry">
                  Trial expiry: {formatDate(subscription?.trial_end_date)}
                </p>
              </div>
              <div className="rounded-lg bg-[#0A192F]/10 p-3">
                <ShieldCheck size={28} weight="duotone" className="text-[#0A192F]" />
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="border-[#E2E8F0] hover:shadow-md transition-shadow" data-testid="company-dashboard-renewal-card">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-[#4B5563]">Renewal / Billing</p>
                <p className="mt-1 text-lg font-bold text-[#0A192F]" data-testid="company-dashboard-renewal-date">
                  {formatDate(subscription?.next_billing_date || subscription?.current_period_end)}
                </p>
                <p className="mt-1 text-xs text-[#4B5563]">
                  Last payment: {subscription?.last_payment_amount ? formatCurrency(subscription.last_payment_amount) : 'Not available yet'}
                </p>
              </div>
              <div className="rounded-lg bg-[#F57F17]/10 p-3">
                <Buildings size={28} weight="duotone" className="text-[#F57F17]" />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-[1.3fr_0.7fr]">
        <Card className="border-[#E2E8F0]" data-testid="company-dashboard-overview-card">
          <CardHeader className="border-b border-[#E2E8F0]">
            <CardTitle className="text-lg font-semibold text-[#0A192F]">Company overview</CardTitle>
          </CardHeader>
          <CardContent className="grid grid-cols-1 gap-4 p-6 md:grid-cols-2">
            <div className="rounded-xl border border-[#E2E8F0] bg-[#F7F8F9] p-4">
              <p className="text-xs uppercase tracking-[0.18em] text-[#4B5563]">Current month payroll</p>
              <p className="mt-3 text-3xl font-bold text-[#0A192F]" data-testid="company-dashboard-payroll-cost">
                {formatCurrency(stats?.current_month_payroll_cost || 0)}
              </p>
              <p className="mt-2 text-sm text-[#4B5563]">Live value pulled from your payroll records.</p>
            </div>
            <div className="rounded-xl border border-[#E2E8F0] bg-white p-4">
              <p className="text-xs uppercase tracking-[0.18em] text-[#4B5563]">Attendance this month</p>
              <p className="mt-3 text-3xl font-bold text-[#0A192F]" data-testid="company-dashboard-attendance-count">
                {stats?.pending_attendance_count || 0}
              </p>
              <p className="mt-2 text-sm text-[#4B5563]">Current month attendance captured across sites.</p>
            </div>
          </CardContent>
        </Card>

        <Card className="border-[#E2E8F0]" data-testid="company-dashboard-plan-summary-card">
          <CardHeader className="border-b border-[#E2E8F0]">
            <CardTitle className="text-lg font-semibold text-[#0A192F]">Plan details</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4 p-6">
            <div className="flex items-center justify-between gap-4">
              <span className="text-sm text-[#4B5563]">Company</span>
              <span className="text-right font-semibold text-[#0A192F]" data-testid="company-dashboard-plan-company">
                {subscription?.company_name || user?.company_name}
              </span>
            </div>
            <div className="flex items-center justify-between gap-4">
              <span className="text-sm text-[#4B5563]">Current plan</span>
              <span className="font-semibold text-[#0A192F]" data-testid="company-dashboard-plan-name">{subscription?.plan}</span>
            </div>
            <div className="flex items-center justify-between gap-4">
              <span className="text-sm text-[#4B5563]">Status</span>
              <span className="font-semibold capitalize text-[#0A192F]" data-testid="company-dashboard-plan-status">
                {subscription?.subscription_status}
              </span>
            </div>
            <div className="flex items-center justify-between gap-4">
              <span className="text-sm text-[#4B5563]">Employee cap</span>
              <span className="font-semibold text-[#0A192F]">
                {employeeLimit >= 9999 ? 'Unlimited' : employeeLimit}
              </span>
            </div>

            {subscription?.message && (
              <div className="flex gap-3 rounded-xl border border-[#F9D8BA] bg-[#FFF4EB] p-4" data-testid="company-dashboard-plan-message">
                <WarningCircle size={20} weight="fill" className="mt-0.5 text-[#FF5A00]" />
                <p className="text-sm text-[#7A3B15]">{subscription.message}</p>
              </div>
            )}

            <Button className="w-full bg-[#0A192F] text-white hover:bg-[#112240]" onClick={() => navigate('/billing')} data-testid="company-dashboard-manage-plan-button">
              Manage billing
            </Button>
          </CardContent>
        </Card>
      </div>

      <Card className="border-[#E2E8F0]" data-testid="company-dashboard-quick-actions-card">
        <CardHeader className="border-b border-[#E2E8F0]">
          <CardTitle className="text-lg font-semibold text-[#0A192F]">Quick Actions</CardTitle>
        </CardHeader>
        <CardContent className="p-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
            <Button className="h-20 flex-col gap-2 border-2 border-[#E2E8F0] bg-white text-[#0A192F] hover:border-[#FF5A00] hover:bg-[#FF5A00]/5" onClick={() => navigate('/employees')} data-testid="company-dashboard-add-employee-button">
              <Users size={24} weight="duotone" />
              <span>Add Employee</span>
            </Button>
            <Button className="h-20 flex-col gap-2 border-2 border-[#E2E8F0] bg-white text-[#0A192F] hover:border-[#FF5A00] hover:bg-[#FF5A00]/5" onClick={() => navigate('/attendance')} data-testid="company-dashboard-mark-attendance-button">
              <CalendarCheck size={24} weight="duotone" />
              <span>Mark Attendance</span>
            </Button>
            <Button className="h-20 flex-col gap-2 border-2 border-[#E2E8F0] bg-white text-[#0A192F] hover:border-[#FF5A00] hover:bg-[#FF5A00]/5" onClick={() => navigate('/payroll')} data-testid="company-dashboard-generate-payroll-button">
              <CurrencyInr size={24} weight="duotone" />
              <span>Generate Payroll</span>
            </Button>
            <Button className="h-20 flex-col gap-2 border-2 border-[#E2E8F0] bg-white text-[#0A192F] hover:border-[#FF5A00] hover:bg-[#FF5A00]/5" onClick={() => navigate('/reports')} data-testid="company-dashboard-view-reports-button">
              <ChartLine size={24} weight="duotone" />
              <span>View Reports</span>
            </Button>
          </div>
        </CardContent>
      </Card>

      {stats?.pending_payroll_count > 0 && (
        <Card className="border-[#FF5A00] bg-[#FF5A00]/5" data-testid="company-dashboard-pending-actions-card">
          <CardContent className="p-6">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
              <div>
                <p className="font-semibold text-[#0A192F]">Pending Approvals</p>
                <p className="mt-1 text-sm text-[#4B5563]">
                  {stats.pending_payroll_count} payroll records are waiting for approval.
                </p>
              </div>
              <Button className="bg-[#FF5A00] text-white hover:bg-[#E65100]" onClick={() => navigate('/payroll')} data-testid="company-dashboard-review-payroll-button">
                Review now
                <ArrowRight size={18} weight="bold" className="ml-2" />
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}