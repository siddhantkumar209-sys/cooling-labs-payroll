import React, { useState, useEffect } from 'react';
import api from '../utils/api';
import { formatDate } from '../utils/helpers';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../components/ui/dialog';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { Badge } from '../components/ui/badge';
import { toast } from 'sonner';
import { Plus, CalendarBlank } from '@phosphor-icons/react';

export default function AttendancePage() {
  const [attendance, setAttendance] = useState([]);
  const [employees, setEmployees] = useState([]);
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [bulkMode, setBulkMode] = useState(false);
  const [siteFilter, setSiteFilter] = useState('all');

  const [formData, setFormData] = useState({
    emp_id: '',
    site_id: '',
    date: new Date().toISOString().split('T')[0],
    status: 'Present',
  });

  const [bulkData, setBulkData] = useState({
    site_id: '',
    date: new Date().toISOString().split('T')[0],
    entries: [],
  });

  useEffect(() => {
    fetchAttendance();
    fetchEmployees();
    fetchSites();
  }, []);

  const fetchAttendance = async () => {
    try {
      const response = await api.get('/attendance');
      setAttendance(response.data);
    } catch (error) {
      toast.error('Failed to fetch attendance');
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
      await api.post('/attendance', formData);
      toast.success('Attendance marked successfully');
      setDialogOpen(false);
      resetForm();
      fetchAttendance();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to mark attendance');
    }
  };

  const handleBulkSubmit = async (e) => {
    e.preventDefault();
    try {
      const response = await api.post('/attendance/bulk', bulkData);
      toast.success(`Attendance marked for ${response.data.success_count} employees`);
      if (response.data.error_count > 0) {
        toast.warning(`${response.data.error_count} entries failed`);
      }
      setDialogOpen(false);
      resetForm();
      fetchAttendance();
    } catch (error) {
      toast.error('Failed to submit bulk attendance');
    }
  };

  const handleSiteSelect = (siteId) => {
    const siteEmployees = employees.filter(emp => emp.current_site_id === siteId);
    const entries = siteEmployees.map(emp => ({
      emp_id: emp.emp_id,
      name: emp.name,
      status: 'Present',
    }));
    setBulkData(prev => ({
      ...prev,
      site_id: siteId,
      entries,
    }));
  };

  const updateBulkEntry = (index, field, value) => {
    setBulkData(prev => {
      const nextEntries = [...prev.entries];
      nextEntries[index] = {
        ...nextEntries[index],
        [field]: value,
      };

      return {
        ...prev,
        entries: nextEntries,
      };
    });
  };

  const resetForm = () => {
    setFormData({
      emp_id: '',
      site_id: '',
      date: new Date().toISOString().split('T')[0],
      status: 'Present',
    });
    setBulkData({
      site_id: '',
      date: new Date().toISOString().split('T')[0],
      entries: [],
    });
    setBulkMode(false);
  };

  const filteredAttendance = siteFilter === 'all' 
    ? attendance 
    : attendance.filter(att => att.site_id === siteFilter);

  if (loading) {
    return <div className="text-center py-12" data-testid="attendance-loading">Loading attendance...</div>;
  }

  return (
    <div className="space-y-6" data-testid="attendance-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }}>
            Attendance Management
          </h1>
          <p className="text-[#4B5563] mt-1">Mark and track employee attendance</p>
        </div>
        <div className="flex gap-2">
          <Button
            onClick={() => { setBulkMode(false); setDialogOpen(true); }}
            className="bg-[#0A192F] hover:bg-[#112240] text-white"
            data-testid="mark-single-attendance-button"
          >
            <Plus size={20} weight="bold" className="mr-2" />
            Single Entry
          </Button>
          <Button
            onClick={() => { setBulkMode(true); setDialogOpen(true); }}
            className="bg-[#FF5A00] hover:bg-[#E65100] text-white"
            data-testid="mark-bulk-attendance-button"
          >
            <CalendarBlank size={20} weight="bold" className="mr-2" />
            Bulk Entry
          </Button>
        </div>
      </div>

      {/* Single Entry Dialog */}
      <Dialog open={dialogOpen && !bulkMode} onOpenChange={(open) => { if (!open) resetForm(); setDialogOpen(open); }}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Mark Attendance</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleSubmit} className="space-y-4" data-testid="attendance-form">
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
                data-testid="attendance-date-input"
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="status">Status *</Label>
              <Select value={formData.status} onValueChange={(value) => setFormData({ ...formData, status: value })}>
                <SelectTrigger data-testid="attendance-status-select">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Present">Present</SelectItem>
                  <SelectItem value="HalfDay">Half Day</SelectItem>
                  <SelectItem value="Leave">Leave</SelectItem>
                  <SelectItem value="Absent">Absent</SelectItem>
                  <SelectItem value="WO">Week Off</SelectItem>
                  <SelectItem value="Holiday">Holiday</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="flex justify-end gap-2 pt-4">
              <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }}>
                Cancel
              </Button>
              <Button type="submit" className="bg-[#0A192F] hover:bg-[#112240]" data-testid="save-attendance-button">
                Mark Attendance
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Bulk Entry Dialog */}
      <Dialog open={dialogOpen && bulkMode} onOpenChange={(open) => { if (!open) resetForm(); setDialogOpen(open); }}>
        <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Bulk Attendance Entry</DialogTitle>
          </DialogHeader>
          <form onSubmit={handleBulkSubmit} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="bulk_site">Site *</Label>
                <Select value={bulkData.site_id} onValueChange={handleSiteSelect} required>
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
                <Label htmlFor="bulk_date">Date *</Label>
                <Input
                  id="bulk_date"
                  type="date"
                  value={bulkData.date}
                  onChange={(e) => setBulkData({ ...bulkData, date: e.target.value })}
                  required
                />
              </div>
            </div>
            {bulkData.entries.length > 0 && (
              <div className="border border-[#E2E8F0] rounded-md overflow-hidden">
                <Table>
                  <TableHeader>
                    <TableRow className="bg-[#F7F8F9]">
                      <TableHead>Emp ID</TableHead>
                      <TableHead>Name</TableHead>
                      <TableHead>Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {bulkData.entries.map((entry, index) => (
                      <TableRow key={index}>
                        <TableCell className="font-medium">{entry.emp_id}</TableCell>
                        <TableCell>{entry.name}</TableCell>
                        <TableCell>
                          <Select
                            value={entry.status}
                            onValueChange={(value) => updateBulkEntry(index, 'status', value)}
                          >
                            <SelectTrigger className="w-32">
                              <SelectValue />
                            </SelectTrigger>
                            <SelectContent>
                              <SelectItem value="Present">Present</SelectItem>
                              <SelectItem value="HalfDay">Half Day</SelectItem>
                              <SelectItem value="Leave">Leave</SelectItem>
                              <SelectItem value="Absent">Absent</SelectItem>
                              <SelectItem value="WO">Week Off</SelectItem>
                              <SelectItem value="Holiday">Holiday</SelectItem>
                            </SelectContent>
                          </Select>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
            <div className="flex justify-end gap-2 pt-4">
              <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }}>
                Cancel
              </Button>
              <Button
                type="submit"
                className="bg-[#FF5A00] hover:bg-[#E65100]"
                disabled={bulkData.entries.length === 0}
              >
                Submit Bulk Attendance
              </Button>
            </div>
          </form>
        </DialogContent>
      </Dialog>

      {/* Filter */}
      <div className="bg-white p-4 rounded-md border border-[#E2E8F0]">
        <Label htmlFor="site_filter">Filter by Site</Label>
        <Select value={siteFilter} onValueChange={setSiteFilter}>
          <SelectTrigger className="w-full sm:w-64 mt-2" data-testid="site-filter-select">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Sites</SelectItem>
            {sites.map(site => (
              <SelectItem key={site.id} value={site.id}>{site.name}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Table */}
      <div className="bg-white rounded-md border border-[#E2E8F0] shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <Table data-testid="attendance-table">
            <TableHeader>
              <TableRow className="bg-[#F7F8F9]">
                <TableHead className="font-semibold text-[#0B0C10]">Date</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Emp ID</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Employee</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Site</TableHead>
                <TableHead className="font-semibold text-[#0B0C10]">Status</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredAttendance.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={5} className="text-center py-8 text-[#4B5563]">
                    No attendance records found
                  </TableCell>
                </TableRow>
              ) : (
                filteredAttendance.slice(0, 50).map((att) => (
                  <TableRow key={att.id} className="hover:bg-[#F7F8F9] transition-colors">
                    <TableCell className="font-medium">{formatDate(att.date)}</TableCell>
                    <TableCell>{att.emp_id}</TableCell>
                    <TableCell>{att.employee_name || '-'}</TableCell>
                    <TableCell>{att.site_name || '-'}</TableCell>
                    <TableCell>
                      <Badge
                        className={
                          att.status === 'Present'
                            ? 'bg-[#2E7D32]/10 text-[#2E7D32]'
                            : att.status === 'Absent'
                            ? 'bg-[#D32F2F]/10 text-[#D32F2F]'
                            : 'bg-[#4B5563]/10 text-[#4B5563]'
                        }
                      >
                        {att.status}
                      </Badge>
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
