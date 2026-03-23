import React, { useState, useEffect } from 'react';
import api from '../utils/api';
import { formatCurrency, getMonthName } from '../utils/helpers';
import { Button } from '../components/ui/button';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Badge } from '../components/ui/badge';
import { toast } from 'sonner';
import { useAuth } from '../context/AuthContext';
import { CurrencyInr, Check, X } from '@phosphor-icons/react';

export default function PayrollPage() {
  const { user } = useAuth();
  const [payrolls, setPayrolls] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedMonth, setSelectedMonth] = useState(new Date().getMonth() + 1);
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());
  const [selectedPayrolls, setSelectedPayrolls] = useState([]);

  useEffect(() => {
    fetchPayrolls();
  }, [selectedMonth, selectedYear]);

  const fetchPayrolls = async () => {
    setLoading(true);
    try {
      const response = await api.get('/payroll', {
        params: { month: selectedMonth, year: selectedYear },
      });
      setPayrolls(response.data);
    } catch (error) {
      toast.error('Failed to fetch payroll');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    try {
      const response = await api.post('/payroll/generate', {
        month: selectedMonth,
        year: selectedYear,
      });
      toast.success(`Generated payroll for ${response.data.success_count} employees`);
      if (response.data.error_count > 0) {
        toast.warning(`${response.data.error_count} employees failed`);
      }
      fetchPayrolls();
    } catch (error) {
      toast.error('Failed to generate payroll');
    }
  };

  const handleApprove = async (action) => {
    if (selectedPayrolls.length === 0) {
      toast.error('Please select payroll records to approve');
      return;
    }
    try {
      await api.post('/payroll/approve', {
        payroll_ids: selectedPayrolls,
        action: action,
        remarks: '',
      });
      toast.success(`Payroll ${action}d successfully`);
      setSelectedPayrolls([]);
      fetchPayrolls();
    } catch (error) {
      toast.error(`Failed to ${action} payroll`);
    }
  };

  const togglePayrollSelection = (id) => {
    setSelectedPayrolls(prev =>
      prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id]
    );
  };

  const selectAll = () => {
    if (selectedPayrolls.length === payrolls.length) {
      setSelectedPayrolls([]);
    } else {
      setSelectedPayrolls(payrolls.map(p => p.id));
    }
  };

  const canApprove = user?.role === 'HR' || user?.role === 'Accounts' || user?.role === 'Admin';

  return (
    <div className="space-y-6" data-testid="payroll-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }}>
            Payroll Processing
          </h1>
          <p className="text-[#4B5563] mt-1">Manage monthly payroll</p>
        </div>
      </div>

      {/* Controls */}
      <div className="bg-white p-6 rounded-md border border-[#E2E8F0] space-y-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1">
            <Label htmlFor="month">Month</Label>
            <Select value={selectedMonth.toString()} onValueChange={(value) => setSelectedMonth(parseInt(value))}>
              <SelectTrigger className="mt-2" data-testid="month-select">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {Array.from({ length: 12 }, (_, i) => i + 1).map((m) => (
                  <SelectItem key={m} value={m.toString()}>{getMonthName(m)}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex-1">
            <Label htmlFor="year">Year</Label>
            <Select value={selectedYear.toString()} onValueChange={(value) => setSelectedYear(parseInt(value))}>
              <SelectTrigger className="mt-2">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {[2023, 2024, 2025, 2026].map((y) => (
                  <SelectItem key={y} value={y.toString()}>{y}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
        <div className="flex gap-2">
          <Button
            onClick={handleGenerate}
            className="bg-[#FF5A00] hover:bg-[#E65100] text-white"
            data-testid="generate-payroll-button"
          >
            <CurrencyInr size={20} weight="bold" className="mr-2" />
            Generate Payroll
          </Button>
          {canApprove && selectedPayrolls.length > 0 && (
            <>
              <Button
                onClick={() => handleApprove('approve')}
                className="bg-[#2E7D32] hover:bg-[#1B5E20] text-white"
                data-testid="approve-payroll-button"
              >
                <Check size={20} weight="bold" className="mr-2" />
                Approve ({selectedPayrolls.length})
              </Button>
              <Button
                onClick={() => handleApprove('reject')}
                variant="destructive"
                data-testid="reject-payroll-button"
              >
                <X size={20} weight="bold" className="mr-2" />
                Reject
              </Button>
            </>
          )}
        </div>
      </div>

      {/* Payroll Table */}
      <div className="bg-white rounded-md border border-[#E2E8F0] shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          {loading ? (
            <div className="text-center py-12 text-[#4B5563]">Loading payroll...</div>
          ) : payrolls.length === 0 ? (
            <div className="text-center py-12 text-[#4B5563]" data-testid="no-payroll">
              No payroll records found. Generate payroll for {getMonthName(selectedMonth)} {selectedYear}.
            </div>
          ) : (
            <Table data-testid="payroll-table">
              <TableHeader>
                <TableRow className="bg-[#F7F8F9]">
                  {canApprove && (
                    <TableHead>
                      <input
                        type="checkbox"
                        checked={selectedPayrolls.length === payrolls.length}
                        onChange={selectAll}
                        className="w-4 h-4"
                      />
                    </TableHead>
                  )}
                  <TableHead className="font-semibold text-[#0B0C10]">Emp ID</TableHead>
                  <TableHead className="font-semibold text-[#0B0C10]">Name</TableHead>
                  <TableHead className="font-semibold text-[#0B0C10] text-right">Days</TableHead>
                  <TableHead className="font-semibold text-[#0B0C10] text-right">Gross</TableHead>
                  <TableHead className="font-semibold text-[#0B0C10] text-right">Deductions</TableHead>
                  <TableHead className="font-semibold text-[#0B0C10] text-right">Net Pay</TableHead>
                  <TableHead className="font-semibold text-[#0B0C10]">Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {payrolls.map((payroll) => (
                  <TableRow key={payroll.id} className="hover:bg-[#F7F8F9] transition-colors">
                    {canApprove && (
                      <TableCell>
                        <input
                          type="checkbox"
                          checked={selectedPayrolls.includes(payroll.id)}
                          onChange={() => togglePayrollSelection(payroll.id)}
                          className="w-4 h-4"
                        />
                      </TableCell>
                    )}
                    <TableCell className="font-medium">{payroll.emp_id}</TableCell>
                    <TableCell>{payroll.employee_name || '-'}</TableCell>
                    <TableCell className="text-right tabular-nums">{payroll.paid_days}</TableCell>
                    <TableCell className="text-right tabular-nums">{formatCurrency(payroll.gross_earnings)}</TableCell>
                    <TableCell className="text-right tabular-nums">{formatCurrency(payroll.total_deductions)}</TableCell>
                    <TableCell className="text-right tabular-nums font-semibold">{formatCurrency(payroll.net_pay)}</TableCell>
                    <TableCell>
                      <Badge
                        className={
                          payroll.status === 'Approved'
                            ? 'bg-[#2E7D32]/10 text-[#2E7D32]'
                            : payroll.status === 'Draft'
                            ? 'bg-[#4B5563]/10 text-[#4B5563]'
                            : 'bg-[#F57F17]/10 text-[#F57F17]'
                        }
                      >
                        {payroll.status}
                      </Badge>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </div>
      </div>

      {payrolls.length > 0 && (
        <div className="bg-white p-6 rounded-md border border-[#E2E8F0]">
          <h3 className="font-semibold text-[#0A192F] mb-4">Summary</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-[#4B5563]">Total Employees</p>
              <p className="text-2xl font-bold text-[#0B0C10] tabular-nums">{payrolls.length}</p>
            </div>
            <div>
              <p className="text-sm text-[#4B5563]">Total Gross</p>
              <p className="text-2xl font-bold text-[#0B0C10] tabular-nums">
                {formatCurrency(payrolls.reduce((sum, p) => sum + p.gross_earnings, 0))}
              </p>
            </div>
            <div>
              <p className="text-sm text-[#4B5563]">Total Deductions</p>
              <p className="text-2xl font-bold text-[#D32F2F] tabular-nums">
                {formatCurrency(payrolls.reduce((sum, p) => sum + p.total_deductions, 0))}
              </p>
            </div>
            <div>
              <p className="text-sm text-[#4B5563]">Total Net Pay</p>
              <p className="text-2xl font-bold text-[#2E7D32] tabular-nums">
                {formatCurrency(payrolls.reduce((sum, p) => sum + p.net_pay, 0))}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
