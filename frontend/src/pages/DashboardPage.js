import React, { useState, useEffect } from 'react';
import api from '../utils/api';
import { formatCurrency } from '../utils/helpers';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Users, MapPin, CalendarCheck, CurrencyInr } from '@phosphor-icons/react';

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await api.get('/dashboard/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-12" data-testid="dashboard-loading">Loading dashboard...</div>;
  }

  const statCards = [
    {
      title: 'Active Employees',
      value: stats?.total_active_employees || 0,
      icon: Users,
      color: 'text-[#FF5A00]',
      bg: 'bg-[#FF5A00]/10',
    },
    {
      title: 'Total Sites',
      value: stats?.total_sites || 0,
      icon: MapPin,
      color: 'text-[#2E7D32]',
      bg: 'bg-[#2E7D32]/10',
    },
    {
      title: 'Attendance Records',
      value: stats?.pending_attendance_count || 0,
      icon: CalendarCheck,
      color: 'text-[#0A192F]',
      bg: 'bg-[#0A192F]/10',
    },
    {
      title: 'Payroll Cost (Current Month)',
      value: formatCurrency(stats?.current_month_payroll_cost || 0),
      icon: CurrencyInr,
      color: 'text-[#F57F17]',
      bg: 'bg-[#F57F17]/10',
    },
  ];

  return (
    <div className="space-y-6" data-testid="dashboard-page">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="dashboard-heading">
          Dashboard
        </h1>
        <p className="text-[#4B5563] mt-1">Overview of your payroll system</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4" data-testid="stats-grid">
        {statCards.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <Card key={index} className="border border-[#E2E8F0] shadow-sm hover:shadow-md transition-shadow" data-testid={`stat-card-${index}`}>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-[#4B5563] uppercase tracking-wide">{stat.title}</p>
                    <p className="text-2xl font-bold text-[#0B0C10] mt-2 tabular-nums">{stat.value}</p>
                  </div>
                  <div className={`${stat.bg} ${stat.color} p-3 rounded-md`}>
                    <Icon size={28} weight="duotone" />
                  </div>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Site-wise Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="border border-[#E2E8F0] shadow-sm" data-testid="site-distribution-card">
          <CardHeader className="border-b border-[#E2E8F0]">
            <CardTitle className="text-lg font-semibold text-[#0A192F]">Site-wise Employee Distribution</CardTitle>
          </CardHeader>
          <CardContent className="p-6">
            {stats?.site_wise_count && stats.site_wise_count.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={stats.site_wise_count}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="site_name" tick={{ fill: '#4B5563', fontSize: 12 }} />
                  <YAxis tick={{ fill: '#4B5563', fontSize: 12 }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#fff',
                      border: '1px solid #E2E8F0',
                      borderRadius: '6px',
                    }}
                  />
                  <Bar dataKey="count" fill="#FF5A00" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-64 flex items-center justify-center text-[#4B5563]">
                No site data available
              </div>
            )}
          </CardContent>
        </Card>

        <Card className="border border-[#E2E8F0] shadow-sm" data-testid="pending-approvals-card">
          <CardHeader className="border-b border-[#E2E8F0]">
            <CardTitle className="text-lg font-semibold text-[#0A192F]">Pending Actions</CardTitle>
          </CardHeader>
          <CardContent className="p-6">
            <div className="space-y-4">
              <div className="flex items-center justify-between p-4 bg-[#F7F8F9] rounded-md border border-[#E2E8F0]">
                <div>
                  <p className="font-semibold text-[#0B0C10]">Pending Payroll Approvals</p>
                  <p className="text-sm text-[#4B5563] mt-1">Requires your attention</p>
                </div>
                <div className="text-2xl font-bold text-[#FF5A00] tabular-nums">
                  {stats?.pending_payroll_count || 0}
                </div>
              </div>
              <div className="flex items-center justify-between p-4 bg-[#F7F8F9] rounded-md border border-[#E2E8F0]">
                <div>
                  <p className="font-semibold text-[#0B0C10]">Total Attendance Records</p>
                  <p className="text-sm text-[#4B5563] mt-1">Current month</p>
                </div>
                <div className="text-2xl font-bold text-[#0A192F] tabular-nums">
                  {stats?.pending_attendance_count || 0}
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
