import React from 'react';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { FileText, Download } from '@phosphor-icons/react';
import { toast } from 'sonner';

export default function ReportsPage() {
  const handleExport = (reportType) => {
    toast.info(`Export ${reportType} feature will be available soon`);
  };

  const reports = [
    {
      title: 'Employee Master Report',
      description: 'Complete list of all employees with details',
      type: 'employees',
    },
    {
      title: 'Attendance Report',
      description: 'Monthly attendance summary by employee',
      type: 'attendance',
    },
    {
      title: 'Payroll Summary',
      description: 'Monthly payroll details with earnings and deductions',
      type: 'payroll',
    },
    {
      title: 'PF Working Sheet',
      description: 'Provident Fund calculation sheet for compliance',
      type: 'pf',
    },
    {
      title: 'ESI Working Sheet',
      description: 'ESI contribution details for all eligible employees',
      type: 'esi',
    },
    {
      title: 'Site-wise Labour Report',
      description: 'Employee distribution across all sites',
      type: 'site_wise',
    },
  ];

  return (
    <div className="space-y-6" data-testid="reports-page">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }}>
          Reports & Export
        </h1>
        <p className="text-[#4B5563] mt-1">Download various reports and compliance sheets</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" data-testid="reports-grid">
        {reports.map((report, index) => (
          <Card key={index} className="border border-[#E2E8F0] shadow-sm hover:shadow-md transition-shadow">
            <CardHeader className="pb-4">
              <div className="flex items-start gap-3">
                <div className="bg-[#0A192F]/10 p-3 rounded-md">
                  <FileText size={24} weight="duotone" className="text-[#0A192F]" />
                </div>
                <div className="flex-1">
                  <CardTitle className="text-lg font-semibold text-[#0A192F]">{report.title}</CardTitle>
                  <p className="text-sm text-[#4B5563] mt-1">{report.description}</p>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <Button
                onClick={() => handleExport(report.type)}
                className="w-full bg-[#FF5A00] hover:bg-[#E65100] text-white"
                data-testid={`export-${report.type}-button`}
              >
                <Download size={20} weight="bold" className="mr-2" />
                Export to Excel
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
