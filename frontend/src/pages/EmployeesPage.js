import React, { useState, useEffect } from 'react';
import api from '../utils/api';
import { formatDate } from '../utils/helpers';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '../components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Badge } from '../components/ui/badge';
import { toast } from 'sonner';
import { Plus, MagnifyingGlass, PencilSimple } from '@phosphor-icons/react';

export default function EmployeesPage() {
  const [employees, setEmployees] = useState([]);
  const [trades, setTrades] = useState([]);
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editMode, setEditMode] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  
  const [formData, setFormData] = useState({
    emp_id: '',
    name: '',
    trade_id: '',
    mobile: '',
    aadhaar: '',
    pan: '',
    bank_name: '',
    bank_account: '',
    bank_ifsc: '',
    uan: '',
    esi_no: '',
    current_site_id: '',
    status: 'Active',
    date_of_joining: new Date().toISOString().split('T')[0],
  });

  useEffect(() => {
    fetchEmployees();
    fetchTrades();
    fetchSites();
  }, []);

  const fetchEmployees = async () => {
    try {
      const response = await api.get('/employees');
      setEmployees(response.data);
    } catch (error) {
      toast.error('Failed to fetch employees');
    } finally {
      setLoading(false);
    }
  };

  const fetchTrades = async () => {
    try {
      const response = await api.get('/trades');
      setTrades(response.data);
    } catch (error) {
      console.error('Error fetching trades:', error);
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
      if (editMode) {
        await api.put(`/employees/${formData.emp_id}`, formData);
        toast.success('Employee updated successfully');
      } else {
        await api.post('/employees', formData);
        toast.success('Employee created successfully');
      }
      setDialogOpen(false);
      resetForm();
      fetchEmployees();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Operation failed');
    }
  };

  const handleEdit = (employee) => {
    setFormData({
      emp_id: employee.emp_id,
      name: employee.name,
      trade_id: employee.trade_id || '',
      mobile: employee.mobile || '',
      aadhaar: employee.aadhaar || '',
      pan: employee.pan || '',
      bank_name: employee.bank_name || '',
      bank_account: employee.bank_account || '',
      bank_ifsc: employee.bank_ifsc || '',
      uan: employee.uan || '',
      esi_no: employee.esi_no || '',
      current_site_id: employee.current_site_id || '',
      status: employee.status || 'Active',
    });
    setEditMode(true);
    setDialogOpen(true);
  };

  const resetForm = () => {
    setFormData({
      emp_id: '',
      name: '',
      trade_id: '',
      mobile: '',
      aadhaar: '',
      pan: '',
      bank_name: '',
      bank_account: '',
      bank_ifsc: '',
      uan: '',
      esi_no: '',
      current_site_id: '',
      status: 'Active',
      date_of_joining: new Date().toISOString().split('T')[0],
    });
    setEditMode(false);
  };

  const filteredEmployees = employees.filter(emp => {
    const matchesSearch = emp.name.toLowerCase().includes(searchTerm.toLowerCase()) || 
                         emp.emp_id.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesStatus = statusFilter === 'all' || emp.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  if (loading) {
    return <div className="text-center py-12" data-testid="employees-loading">Loading employees...</div>;
  }

  return (
    <div className="space-y-6" data-testid="employees-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }}>
            Employee Master
          </h1>
          <p className="text-[#4B5563] mt-1">Manage employee information</p>
        </div>
        <Dialog open={dialogOpen} onOpenChange={(open) => { setDialogOpen(open); if (!open) resetForm(); }}>
          <DialogTrigger asChild>
            <Button className="bg-[#FF5A00] hover:bg-[#E65100] text-white" data-testid="add-employee-button">
              <Plus size={20} weight="bold" className="mr-2" />
              Add Employee
            </Button>
          </DialogTrigger>
          <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
            <DialogHeader>
              <DialogTitle>{editMode ? 'Edit Employee' : 'Add New Employee'}</DialogTitle>
            </DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4" data-testid="employee-form">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="emp_id">Employee ID *</Label>
                  <Input
                    id="emp_id"
                    value={formData.emp_id}
                    onChange={(e) => setFormData({ ...formData, emp_id: e.target.value })}
                    required
                    disabled={editMode}
                    data-testid="employee-id-input"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="name">Full Name *</Label>
                  <Input
                    id="name"
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    required
                    data-testid="employee-name-input"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="trade_id">Trade</Label>
                  <Select value={formData.trade_id} onValueChange={(value) => setFormData({ ...formData, trade_id: value })}>
                    <SelectTrigger data-testid="employee-trade-select">
                      <SelectValue placeholder="Select trade" />
                    </SelectTrigger>
                    <SelectContent>
                      {trades.map(trade => (
                        <SelectItem key={trade.id} value={trade.id}>{trade.name}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="mobile">Mobile</Label>
                  <Input
                    id="mobile"
                    value={formData.mobile}
                    onChange={(e) => setFormData({ ...formData, mobile: e.target.value })}
                    data-testid="employee-mobile-input"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="aadhaar">Aadhaar</Label>
                  <Input
                    id="aadhaar"
                    value={formData.aadhaar}
                    onChange={(e) => setFormData({ ...formData, aadhaar: e.target.value })}
                    maxLength={12}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="pan">PAN</Label>
                  <Input
                    id="pan"
                    value={formData.pan}
                    onChange={(e) => setFormData({ ...formData, pan: e.target.value.toUpperCase() })}
                    maxLength={10}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="uan">UAN</Label>
                  <Input
                    id="uan"
                    value={formData.uan}
                    onChange={(e) => setFormData({ ...formData, uan: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="esi_no">ESI Number</Label>
                  <Input
                    id="esi_no"
                    value={formData.esi_no}
                    onChange={(e) => setFormData({ ...formData, esi_no: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="bank_name">Bank Name</Label>
                  <Input
                    id="bank_name"
                    value={formData.bank_name}
                    onChange={(e) => setFormData({ ...formData, bank_name: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="bank_account">Account Number</Label>
                  <Input
                    id="bank_account"
                    value={formData.bank_account}
                    onChange={(e) => setFormData({ ...formData, bank_account: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="bank_ifsc">IFSC Code</Label>
                  <Input
                    id="bank_ifsc"
                    value={formData.bank_ifsc}
                    onChange={(e) => setFormData({ ...formData, bank_ifsc: e.target.value.toUpperCase() })}
                    maxLength={11}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="current_site_id">Current Site</Label>
                  <Select value={formData.current_site_id} onValueChange={(value) => setFormData({ ...formData, current_site_id: value })}>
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
                {editMode && (
                  <div className="space-y-2">
                    <Label htmlFor="status">Status</Label>
                    <Select value={formData.status} onValueChange={(value) => setFormData({ ...formData, status: value })}>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Active">Active</SelectItem>
                        <SelectItem value="Inactive">Inactive</SelectItem>
                        <SelectItem value="Rejoined">Rejoined</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                )}
              </div>
              <div className="flex justify-end gap-2 pt-4">
                <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }}>
                  Cancel
                </Button>
                <Button type="submit" className="bg-[#0A192F] hover:bg-[#112240]" data-testid="save-employee-button">
                  {editMode ? 'Update' : 'Create'} Employee
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-4 bg-white p-4 rounded-md border border-[#E2E8F0]">
        <div className="relative flex-1">
          <MagnifyingGlass className="absolute left-3 top-1/2 transform -translate-y-1/2 text-[#4B5563]" size={20} />
          <Input
            placeholder="Search by name or ID..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-10"
            data-testid="employee-search-input"
          />
        </div>
        <Select value={statusFilter} onValueChange={setStatusFilter}>
          <SelectTrigger className="w-full sm:w-48" data-testid="status-filter-select">
            <SelectValue placeholder="Filter by status" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Status</SelectItem>
            <SelectItem value="Active">Active</SelectItem>
            <SelectItem value="Inactive">Inactive</SelectItem>
            <SelectItem value="Rejoined">Rejoined</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Table */}
      <div className="bg-white rounded-md border border-[#E2E8F0] shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <Table data-testid="employees-table">
            <TableHeader>
              <TableRow className="bg-[#F7F8F9]">
                <TableHead className="font-semibold text-[#0B0C10]">Emp ID</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Name</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Trade</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Mobile</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Current Site</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Status</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredEmployees.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-8 text-[#4B5563]">
                    No employees found
                  </TableCell>
                </TableRow>
              ) : (
                filteredEmployees.map((employee) => (
                  <TableRow key={employee.emp_id} className="hover:bg-[#F7F8F9] transition-colors">
                    <TableCell className="font-medium text-[#0B0C10]">{employee.emp_id}</TableCell>
                    <TableCell>{employee.name}</TableCell>
                    <TableCell>{employee.trade_name || '-'}</TableCell>
                    <TableCell>{employee.mobile || '-'}</TableCell>
                    <TableCell>{employee.current_site_name || '-'}</TableCell>
                    <TableCell>
                      <Badge
                        className={
                          employee.status === 'Active'
                            ? 'bg-[#2E7D32]/10 text-[#2E7D32] hover:bg-[#2E7D32]/20'
                            : employee.status === 'Inactive'
                            ? 'bg-[#D32F2F]/10 text-[#D32F2F] hover:bg-[#D32F2F]/20'
                            : 'bg-[#F57F17]/10 text-[#F57F17] hover:bg-[#F57F17]/20'
                        }
                      >
                        {employee.status}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleEdit(employee)}
                        className="text-[#0A192F] hover:bg-[#0A192F]/10"
                        data-testid={`edit-employee-${employee.emp_id}`}
                      >
                        <PencilSimple size={18} weight="bold" />
                      </Button>
                    </TableCell>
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
