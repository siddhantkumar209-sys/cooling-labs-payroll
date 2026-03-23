import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { Toaster } from './components/ui/sonner';
import PrivateRoute from './components/PrivateRoute';
import DashboardLayout from './components/DashboardLayout';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import EmployeesPage from './pages/EmployeesPage';
import AttendancePage from './pages/AttendancePage';
import OTAdvancePage from './pages/OTAdvancePage';
import SitesPage from './pages/SitesPage';
import PayrollPage from './pages/PayrollPage';
import ReportsPage from './pages/ReportsPage';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          
          <Route element={<PrivateRoute><DashboardLayout /></PrivateRoute>}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/employees" element={<PrivateRoute allowedRoles={['Admin', 'HR']}><EmployeesPage /></PrivateRoute>} />
            <Route path="/attendance" element={<PrivateRoute allowedRoles={['Admin', 'HR', 'Supervisor']}><AttendancePage /></PrivateRoute>} />
            <Route path="/ot-advance" element={<PrivateRoute allowedRoles={['Admin', 'HR', 'Supervisor']}><OTAdvancePage /></PrivateRoute>} />
            <Route path="/sites" element={<PrivateRoute allowedRoles={['Admin', 'HR']}><SitesPage /></PrivateRoute>} />
            <Route path="/payroll" element={<PrivateRoute allowedRoles={['Admin', 'HR', 'Accounts']}><PayrollPage /></PrivateRoute>} />
            <Route path="/reports" element={<PrivateRoute allowedRoles={['Admin', 'HR', 'Accounts']}><ReportsPage /></PrivateRoute>} />
          </Route>
        </Routes>
        <Toaster position="top-right" richColors />
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
