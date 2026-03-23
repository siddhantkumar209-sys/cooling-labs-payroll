import React from 'react';
import { useState, useEffect } from 'react';
import api from '../utils/api';
import { formatCurrency, formatDate } from '../utils/helpers';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '../components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { toast } from 'sonner';
import { Plus, ClockCounterClockwise } from '@phosphor-icons/react';

export default function OTAdvancePage() {
  const [records, setRecords] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);

  const [formData, setFormData] = useState({
    emp_id: '',
    site_id: '',
    date: new Date().toISOString().split('T')[0],
    ot_hours: '',
    advance_amount: '',
    remarks: '',
  });

  useEffect(() => {
    fetchRecords();
    fetchEmployees();
    fetchSites();
  }, []);

  const fetchRecords = async () => {
    try {
      const response = await api.get('/ot-advance');
      setRecords(response.data);
    } catch (error) {
      toast.error('Failed to fetch records');
    } finally {
      setLoading(false);
    }
  };

  const fetchEmployees = async () => {
    try {
      const response = await api.get('/employees', { params: { status: 'Active' } });
      setEmployees(response.data);
    } catch (error) {
      console.error('Error fetching employees:', error);
    }
  };

  const fetchSites = async () => {
    try {
      const response = await api.get('/sites');
      setSites(response.data);
    } catch (error) {
      console.error('Error fetching sites:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await api.post('/ot-advance', formData);
      toast.success('Record added successfully');
      setDialogOpen(false);
      resetForm();
      fetchRecords();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to add record');
    }
  };

  const resetForm = () => {
    setFormData({
      emp_id: '',
      site_id: '',
      date: new Date().toISOString().split('T')[0],
      ot_hours: '',
      advance_amount: '',
      remarks: '',
    });
  };

  if (loading) {
    return <div className="text-center py-12" data-testid="ot-advance-loading">Loading records...</div>;
  }

  return (
    <div className="space-y-6" data-testid="ot-advance-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }}>
            OT & Advance Management
          </h1>
          <p className="text-[#4B5563] mt-1">Track overtime hours and advance payments</p>
        </div>
        <Dialog open={dialogOpen} onOpenChange={(open) => { setDialogOpen(open); if (!open) resetForm(); }}>
          <DialogTrigger asChild>
            <Button className="bg-[#FF5A00] hover:bg-[#E65100] text-white" data-testid="add-ot-advance-button">
              <Plus size={20} weight="bold" className="mr-2" />
              Add Record
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Add OT / Advance</DialogTitle>
            </DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4" data-testid="ot-advance-form">
              <div className="space-y-2">
                <Label htmlFor="emp_id">Employee *</Label>
                <Select value={formData.emp_id} onValueChange={(value) => setFormData({ ...formData, emp_id: value })} required>
                  <SelectTrigger data-testid="employee-select">
                    <SelectValue placeholder="Select employee" />
                  </SelectTrigger>
                  <SelectContent>
                    {employees.map(emp => (
                      <SelectItem key={emp.emp_id} value={emp.emp_id}>{emp.name} ({emp.emp_id})</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="site_id">Site *</Label>
                <Select value={formData.site_id} onValueChange={(value) => setFormData({ ...formData, site_id: value })} required>
                  <SelectTrigger>
                    <SelectValue placeholder="Select site" />
                  </SelectTrigger>
                  <SelectContent>
                    {sites.map(site => (
                      <SelectItem key={site.id} value={site.id}>{site.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="date">Date *</Label>
                <Input
                  id="date"
                  type="date"
                  value={formData.date}
                  onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                  required
                  data-testid="date-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="ot_hours">OT Hours</Label>
                <Input
                  id="ot_hours"
                  type="number"
                  step="0.5"
                  value={formData.ot_hours}
                  onChange={(e) => setFormData({ ...formData, ot_hours: e.target.value })}
                  data-testid="ot-hours-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="advance_amount">Advance Amount</Label>
                <Input
                  id="advance_amount"
                  type="number"
                  step="0.01"
                  value={formData.advance_amount}
                  onChange={(e) => setFormData({ ...formData, advance_amount: e.target.value })}
                  data-testid="advance-amount-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="remarks">Remarks</Label>
                <Input
                  id="remarks"
                  value={formData.remarks}
                  onChange={(e) => setFormData({ ...formData, remarks: e.target.value })}
                />
              </div>
              <div className="flex justify-end gap-2 pt-4">
                <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }}>
                  Cancel
                </Button>
                <Button type="submit" className="bg-[#0A192F] hover:bg-[#112240]" data-testid="save-ot-advance-button">
                  Save Record
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Table */}
      <div className="bg-white rounded-md border border-[#E2E8F0] shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <Table data-testid="ot-advance-table">
            <TableHeader>
              <TableRow className="bg-[#F7F8F9]">
                <TableHead className="font-semibold text-[#0B0C10]">Date</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Emp ID</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Employee</TableHead>
                <TableHead className="font-semibold text-[#0B0C10] text-right">OT Hours</TableHead>
                <TableHead className="font-semibold text-[#0B0C10] text-right">Advance</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Remarks</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {records.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} className="text-center py-8 text-[#4B5563]">
                    No records found
                  </TableCell>
                </TableRow>
              ) : (
                records.slice(0, 50).map((record) => (
                  <TableRow key={record.id} className="hover:bg-[#F7F8F9] transition-colors">
                    <TableCell className="font-medium">{formatDate(record.date)}</TableCell>
                    <TableCell>{record.emp_id}</TableCell>
                    <TableCell>{record.employee_name || '-'}</TableCell>
                    <TableCell className="text-right tabular-nums">{record.ot_hours.toFixed(2)}</TableCell>
                    <TableCell className="text-right tabular-nums">{formatCurrency(record.advance_amount)}</TableCell>
                    <TableCell className="text-sm text-[#4B5563]">{record.remarks || '-'}</TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </div>
      </div>
    </div>
  );
}
