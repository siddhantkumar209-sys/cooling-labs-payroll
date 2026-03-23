import React, { useMemo, useState } from 'react';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import api from '../utils/api';
import { FileText, Download } from '@phosphor-icons/react';
import { toast } from 'sonner';

export default function ReportsPage() {
  const now = new Date();
  const [selectedMonth, setSelectedMonth] = useState(String(now.getMonth() + 1));
  const [selectedYear, setSelectedYear] = useState(String(now.getFullYear()));
  const [exportingType, setExportingType] = useState(null);

  const monthOptions = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
  ];
  const yearOptions = useMemo(() => {
    const currentYear = now.getFullYear();
    return Array.from({ length: 5 }, (_, index) => String(currentYear - 2 + index));
  }, [now]);

  const reports = [
    {
      title: 'Employee Master Report',
      description: 'Complete list of all employees with details',
      type: 'employees',
      endpoint: '/reports/employees/export',
      usesPeriod: false,
    },
    {
      title: 'Attendance Report',
      description: 'Attendance entries for the selected month and year',
      type: 'attendance',
      endpoint: '/reports/attendance/export',
      usesPeriod: true,
    },
    {
      title: 'Payroll Summary',
      description: 'Payroll details for the selected month and year',
      type: 'payroll',
      endpoint: '/reports/payroll/export',
      usesPeriod: true,
    },
  ];

  const getFilenameFromHeaders = (headers, fallback) => {
    const disposition = headers['content-disposition'] || '';
    const filenameMatch = disposition.match(/filename=([^;]+)/i);
    return filenameMatch ? filenameMatch[1].replace(/"/g, '').trim() : fallback;
  };

  const handleExport = async (report) => {
    setExportingType(report.type);

    try {
      const response = await api.get(report.endpoint, {
        params: report.usesPeriod ? { month: Number(selectedMonth), year: Number(selectedYear) } : undefined,
        responseType: 'blob',
      });

      const filename = getFilenameFromHeaders(response.headers, `${report.type}-report.xlsx`);
      const blob = new Blob([response.data], {
        type: response.headers['content-type'] || 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });

      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(downloadUrl);

      toast.success(`${report.title} downloaded successfully`);
    } catch (error) {
      toast.error(error.response?.data?.detail || `Failed to export ${report.title}`);
    } finally {
      setExportingType(null);
    }
  };

  return (
    <div className="space-y-6" data-testid="reports-page">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="reports-heading">
          Reports & Export
        </h1>
        <p className="text-[#4B5563] mt-1">Download various reports and compliance sheets</p>
      </div>

      <Card className="border border-[#E2E8F0] shadow-sm" data-testid="reports-period-card">
        <CardContent className="grid gap-4 p-6 md:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="reports-month-select">Month</Label>
            <Select value={selectedMonth} onValueChange={setSelectedMonth}>
              <SelectTrigger id="reports-month-select" data-testid="reports-month-select">
                <SelectValue placeholder="Select month" />
              </SelectTrigger>
              <SelectContent>
                {monthOptions.map((month, index) => (
                  <SelectItem key={month} value={String(index + 1)}>{month}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-2">
            <Label htmlFor="reports-year-select">Year</Label>
            <Select value={selectedYear} onValueChange={setSelectedYear}>
              <SelectTrigger id="reports-year-select" data-testid="reports-year-select">
                <SelectValue placeholder="Select year" />
              </SelectTrigger>
              <SelectContent>
                {yearOptions.map((year) => (
                  <SelectItem key={year} value={year}>{year}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <p className="text-sm text-[#4B5563] md:col-span-2" data-testid="reports-period-note">
            Attendance and payroll exports use the selected month and year. Employee Master always exports the current company roster.
          </p>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" data-testid="reports-grid">
        {reports.map((report) => (
          <Card key={report.type} className="border border-[#E2E8F0] shadow-sm hover:shadow-md transition-shadow" data-testid={`report-card-${report.type}`}>
            <CardHeader className="pb-4">
              <div className="flex items-start gap-3">
                <div className="bg-[#0A192F]/10 p-3 rounded-md">
                  <FileText size={24} weight="duotone" className="text-[#0A192F]" />
                </div>
                <div className="flex-1">
                  <CardTitle className="text-lg font-semibold text-[#0A192F]" data-testid={`report-title-${report.type}`}>{report.title}</CardTitle>
                  <p className="text-sm text-[#4B5563] mt-1" data-testid={`report-description-${report.type}`}>{report.description}</p>
                  {report.usesPeriod && (
                    <p className="text-xs text-[#94A3B8] mt-2" data-testid={`report-period-${report.type}`}>
                      Export period: {monthOptions[Number(selectedMonth) - 1]} {selectedYear}
                    </p>
                  )}
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <Button
                onClick={() => handleExport(report)}
                disabled={exportingType === report.type}
                className="w-full bg-[#FF5A00] hover:bg-[#E65100] text-white"
                data-testid={`export-${report.type}-button`}
              >
                <Download size={20} weight="bold" className="mr-2" />
                {exportingType === report.type ? 'Exporting...' : 'Export to Excel'}
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
