import React, { useState } from 'react';
import { Outlet, Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Button } from '../components/ui/button';
import {
  House,
  Users,
  CalendarCheck,
  ClockCounterClockwise,
  MapPin,
  CurrencyInr,
  FileText,
  SignOut,
  List,
  X,
  ChartLine,
  ChatCircleDots
} from '@phosphor-icons/react';

export default function DashboardLayout() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navItems = [
    { path: '/company-dashboard', label: 'Company Home', icon: House, roles: ['Admin', 'HR', 'Supervisor', 'Accounts'] },
    { path: '/billing', label: 'Billing', icon: CurrencyInr, roles: ['Admin'] },
    { path: '/whatsapp-attendance', label: 'WhatsApp', icon: ChatCircleDots, roles: ['Admin', 'Supervisor'] },
    { path: '/dashboard', label: 'Dashboard', icon: ChartLine, roles: ['Admin', 'HR', 'Supervisor', 'Accounts'] },
    { path: '/employees', label: 'Employees', icon: Users, roles: ['Admin', 'HR'] },
    { path: '/attendance', label: 'Attendance', icon: CalendarCheck, roles: ['Admin', 'HR', 'Supervisor'] },
    { path: '/ot-advance', label: 'OT & Advance', icon: ClockCounterClockwise, roles: ['Admin', 'HR', 'Supervisor'] },
    { path: '/sites', label: 'Sites', icon: MapPin, roles: ['Admin', 'HR'] },
    { path: '/payroll', label: 'Payroll', icon: CurrencyInr, roles: ['Admin', 'HR', 'Accounts'] },
    { path: '/reports', label: 'Reports', icon: FileText, roles: ['Admin', 'HR', 'Accounts'] },
  ];

  const filteredNavItems = navItems.filter(item => item.roles.includes(user?.role));

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-[#F7F8F9]" data-testid="dashboard-layout">
      {/* Sidebar - Desktop */}
      <div className="hidden md:fixed md:inset-y-0 md:flex md:w-64 md:flex-col">
        <div className="flex flex-col flex-grow bg-[#0A192F] border-r border-[#112240]">
          <div className="flex items-center h-16 px-6 border-b border-[#112240]">
            <h1 className="text-xl font-bold text-white tracking-tight" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="app-title">
              Payroll System
            </h1>
          </div>
          <nav className="flex-1 px-4 py-6 space-y-1" data-testid="sidebar-nav">
            {filteredNavItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-3 px-4 py-3 text-sm font-medium rounded-md transition-colors ${
                    isActive
                      ? 'bg-[#FF5A00] text-white'
                      : 'text-gray-300 hover:bg-[#112240] hover:text-white'
                  }`}
                  data-testid={`nav-${item.label.toLowerCase().replace(/\s+/g, '-')}`}
                >
                  <Icon size={20} weight={isActive ? 'fill' : 'regular'} />
                  {item.label}
                </Link>
              );
            })}
          </nav>
          <div className="p-4 border-t border-[#112240]">
            <div className="px-4 py-3 mb-3 bg-[#112240] rounded-md" data-testid="sidebar-user-context-card">
              <p className="text-xs text-gray-400 uppercase tracking-wide">Company context</p>
              <p className="text-sm font-semibold text-white mt-1" data-testid="sidebar-user-full-name">{user?.full_name}</p>
              <p className="text-xs text-gray-300 mt-0.5 break-words" data-testid="sidebar-user-email">{user?.email}</p>
              <p className="text-xs text-gray-400 mt-2 uppercase tracking-wide">Company</p>
              <p className="text-sm font-medium text-white mt-1" data-testid="sidebar-company-name">{user?.company_name}</p>
              <p className="text-xs text-gray-400 mt-0.5" data-testid="sidebar-user-role">{user?.role}</p>
            </div>
            <Button
              onClick={handleLogout}
              variant="ghost"
              className="w-full justify-start gap-3 text-gray-300 hover:bg-[#112240] hover:text-white"
              data-testid="logout-button"
            >
              <SignOut size={20} weight="bold" />
              Logout
            </Button>
          </div>
        </div>
      </div>

      {/* Mobile sidebar */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-40 md:hidden">
          <div className="fixed inset-0 bg-black bg-opacity-50" onClick={() => setSidebarOpen(false)} />
          <div className="fixed inset-y-0 left-0 w-64 bg-[#0A192F] border-r border-[#112240] z-50">
            <div className="flex items-center justify-between h-16 px-6 border-b border-[#112240]">
              <h1 className="text-xl font-bold text-white tracking-tight" style={{ fontFamily: 'Chivo, sans-serif' }}>
                Payroll
              </h1>
              <button onClick={() => setSidebarOpen(false)} className="text-gray-300 hover:text-white">
                <X size={24} />
              </button>
            </div>
            <nav className="flex-1 px-4 py-6 space-y-1">
              {filteredNavItems.map((item) => {
                const Icon = item.icon;
                const isActive = location.pathname === item.path;
                return (
                  <Link
                    key={item.path}
                    to={item.path}
                    onClick={() => setSidebarOpen(false)}
                    className={`flex items-center gap-3 px-4 py-3 text-sm font-medium rounded-md transition-colors ${
                      isActive
                        ? 'bg-[#FF5A00] text-white'
                        : 'text-gray-300 hover:bg-[#112240] hover:text-white'
                    }`}
                  >
                    <Icon size={20} weight={isActive ? 'fill' : 'regular'} />
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          </div>
        </div>
      )}

      {/* Main content */}
      <div className="md:pl-64 flex flex-col flex-1">
        {/* Mobile header */}
        <div className="md:hidden sticky top-0 z-10 bg-white border-b border-[#E2E8F0] px-4 py-3 flex items-center justify-between">
          <button onClick={() => setSidebarOpen(true)} className="text-[#0A192F]">
            <List size={24} weight="bold" />
          </button>
          <h1 className="text-lg font-bold text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }}>
            Payroll System
          </h1>
          <div className="w-6" />
        </div>

        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
