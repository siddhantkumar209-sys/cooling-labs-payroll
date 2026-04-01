import React, { useRef, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Badge } from '../components/ui/badge';
import { toast } from 'sonner';
import {
  WhatsappLogo,
  Copy,
  CheckCircle,
  XCircle,
  Code,
  PlayCircle,
  Info,
} from '@phosphor-icons/react';

const messageExamples = [
  { title: 'Attendance - Present', message: 'ATT EMP001 Present SITE1', description: 'Mark employee present at site' },
  { title: 'Attendance - Half Day', message: 'ATT EMP001 HalfDay SITE1', description: 'Mark employee half day' },
  { title: 'Attendance - Leave', message: 'ATT EMP001 Leave SITE1', description: 'Mark employee on leave' },
  { title: 'Overtime', message: 'OT EMP001 4.5 SITE1', description: 'Record 4.5 hours overtime' },
  { title: 'Advance Payment', message: 'ADV EMP001 500 SITE1', description: 'Record ₹500 advance' },
  { title: 'With Date', message: 'ATT EMP001 Present SITE1 2026-03-23', description: 'Mark for specific date' },
];

export default function WhatsAppAttendancePage() {
  const { user } = useAuth();
  const [testMessage, setTestMessage] = useState('ATT EMP001 Present SITE1');
  const [parsedResult, setParsedResult] = useState(null);
  const webhookInputRef = useRef(null);

  const webhookUrl = `${process.env.REACT_APP_BACKEND_URL}/api/whatsapp/webhook`;
  const supervisorContacts = [
    {
      label: 'Primary supervisor line',
      value: 'Link your verified supervisor number in Twilio sandbox',
      status: 'Ready for linking',
    },
    {
      label: 'Company admin fallback',
      value: user?.email || 'admin@company.com',
      status: 'Configured',
    },
  ];

  const recentMessages = [
    {
      title: 'Last parser preview',
      timestamp: 'Just now',
      value: parsedResult?.valid ? `${parsedResult.type.toUpperCase()} • ${parsedResult.empId} • ${parsedResult.site}` : 'Run a parser test to preview the latest message',
      state: parsedResult?.valid ? 'Preview ready' : 'Waiting',
    },
    {
      title: 'Webhook destination',
      timestamp: 'Live',
      value: webhookUrl,
      state: 'Configured',
    },
    {
      title: 'Supervisor note',
      timestamp: 'Guide',
      value: 'Share the ATT / OT / ADV command format with every supervisor before rollout.',
      state: 'Recommended',
    },
  ];

  const copyToClipboard = async (text) => {
    try {
      if (!navigator.clipboard?.writeText) {
        throw new Error('Clipboard API unavailable');
      }

      await navigator.clipboard.writeText(text);
      toast.success('Copied to clipboard!');
    } catch (error) {
      webhookInputRef.current?.focus();
      webhookInputRef.current?.select();
      toast.info('Copy blocked in this browser, please copy manually');
    }
  };

  const parseTestMessage = () => {
    const patterns = {
      attendance: /^ATT\s+(\w+)\s+(Present|HalfDay|Leave|Absent|WO|Holiday)\s+(\w+)/i,
      ot: /^OT\s+(\w+)\s+(\d+\.?\d*)\s+(\w+)/i,
      advance: /^ADV\s+(\w+)\s+(\d+\.?\d*)\s+(\w+)/i,
    };

    let result = null;

    if (patterns.attendance.test(testMessage)) {
      const match = testMessage.match(patterns.attendance);
      result = { type: 'attendance', valid: true, empId: match[1], status: match[2], site: match[3] };
    } else if (patterns.ot.test(testMessage)) {
      const match = testMessage.match(patterns.ot);
      result = { type: 'ot', valid: true, empId: match[1], hours: match[2], site: match[3] };
    } else if (patterns.advance.test(testMessage)) {
      const match = testMessage.match(patterns.advance);
      result = { type: 'advance', valid: true, empId: match[1], amount: match[2], site: match[3] };
    } else {
      result = { valid: false, error: 'Invalid message format' };
    }

    setParsedResult(result);
    toast.success('Message parsed!');
  };

  return (
    <div className="space-y-6" data-testid="whatsapp-attendance-page">
      <div className="flex items-center gap-4">
        <div className="rounded-lg bg-[#25D366] p-3">
          <WhatsappLogo size={32} weight="fill" className="text-white" />
        </div>
        <div>
          <h1 className="text-3xl font-bold text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="whatsapp-heading">
            WhatsApp Attendance
          </h1>
          <p className="mt-1 text-[#4B5563]">Mark attendance, OT, and advances through the supervisor WhatsApp workflow.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-[1.1fr_0.9fr]">
        <Card className="border-[#25D366]" data-testid="whatsapp-integration-status-card">
          <CardHeader className="border-b border-[#E2E8F0]">
            <div className="flex items-center justify-between">
              <CardTitle className="text-lg">Integration Status</CardTitle>
              <Badge className="bg-[#25D366] text-white" data-testid="whatsapp-integration-status-badge">
                <CheckCircle size={16} weight="fill" className="mr-1" />
                Configured
              </Badge>
            </div>
          </CardHeader>
          <CardContent className="space-y-4 p-6">
            <div>
              <Label className="text-sm font-semibold text-[#0A192F]">Webhook URL</Label>
              <div className="mt-2 flex gap-2">
                <Input ref={webhookInputRef} value={webhookUrl} readOnly onClick={() => webhookInputRef.current?.select()} className="font-mono text-sm" data-testid="whatsapp-webhook-url-input" />
                <Button onClick={() => copyToClipboard(webhookUrl)} variant="outline" className="flex-shrink-0" data-testid="whatsapp-copy-webhook-button">
                  <Copy size={18} />
                </Button>
              </div>
              <p className="mt-1 text-xs text-[#4B5563]">Configure this URL inside your Twilio WhatsApp sandbox settings.</p>
            </div>

            <div className="rounded-lg border border-blue-200 bg-blue-50 p-4">
              <div className="flex gap-2">
                <Info size={20} weight="fill" className="mt-0.5 flex-shrink-0 text-blue-600" />
                <div className="text-sm text-blue-900">
                  <p className="mb-1 font-semibold">Setup instructions:</p>
                  <ol className="list-inside list-decimal space-y-1 text-xs">
                    <li>Create a Twilio account and activate WhatsApp Sandbox.</li>
                    <li>Copy the webhook URL above.</li>
                    <li>Paste it in Twilio Console → Sandbox Settings → “When a message comes in”.</li>
                    <li>Save and test by sending a sample message from a supervisor device.</li>
                  </ol>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="border-[#E2E8F0]" data-testid="whatsapp-supervisor-card">
          <CardHeader className="border-b border-[#E2E8F0]">
            <CardTitle className="text-lg">Supervisor access</CardTitle>
            <CardDescription>Keep rollout contacts and instructions visible for the ops team.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 p-6">
            {supervisorContacts.map((contact, index) => (
              <div key={contact.label} className="rounded-xl border border-[#E2E8F0] p-4" data-testid={`whatsapp-supervisor-contact-${index}`}>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="font-semibold text-[#0A192F]">{contact.label}</p>
                    <p className="mt-1 text-sm text-[#4B5563]">{contact.value}</p>
                  </div>
                  <Badge variant="outline" className="border-[#D6DBE1] text-[#0A192F]">{contact.status}</Badge>
                </div>
              </div>
            ))}

            <div className="rounded-xl border border-dashed border-[#C7D2FE] bg-[#F8FAFF] p-4" data-testid="whatsapp-supervisor-note">
              <p className="text-sm font-semibold text-[#0A192F]">Supervisor rollout checklist</p>
              <ul className="mt-2 list-disc space-y-2 pl-5 text-sm text-[#4B5563]">
                <li>Save the Twilio sandbox number on each supervisor phone.</li>
                <li>Share the exact site codes they should use.</li>
                <li>Run one parser test here before live attendance starts.</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card className="border-[#E2E8F0]" data-testid="whatsapp-recent-logs-card">
        <CardHeader className="border-b border-[#E2E8F0]">
          <CardTitle className="text-lg">Recent activity / last messages</CardTitle>
          <CardDescription>Quick view of the latest parser preview and webhook destination.</CardDescription>
        </CardHeader>
        <CardContent className="grid grid-cols-1 gap-4 p-6 md:grid-cols-3">
          {recentMessages.map((message, index) => (
            <div key={message.title} className="rounded-xl border border-[#E2E8F0] bg-white p-4" data-testid={`whatsapp-recent-log-${index}`}>
              <div className="flex items-center justify-between gap-2">
                <p className="text-sm font-semibold text-[#0A192F]">{message.title}</p>
                <Badge variant="outline" className="border-[#D6DBE1] text-[#0A192F]">{message.state}</Badge>
              </div>
              <p className="mt-3 break-words text-sm text-[#4B5563]">{message.value}</p>
              <p className="mt-3 text-xs uppercase tracking-[0.18em] text-[#94A3B8]">{message.timestamp}</p>
            </div>
          ))}
        </CardContent>
      </Card>

      <Card className="border-[#E2E8F0]" data-testid="whatsapp-message-format-card">
        <CardHeader className="border-b border-[#E2E8F0]">
          <CardTitle className="flex items-center gap-2 text-lg">
            <Code size={20} weight="duotone" />
            Message Formats
          </CardTitle>
          <CardDescription>Use these exact formats when supervisors send WhatsApp messages.</CardDescription>
        </CardHeader>
        <CardContent className="p-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
            {messageExamples.map((example, index) => (
              <div
                key={example.title}
                className="cursor-pointer rounded-lg border border-[#E2E8F0] p-4 transition-colors hover:border-[#FF5A00]"
                onClick={() => setTestMessage(example.message)}
                data-testid={`whatsapp-message-example-${index}`}
              >
                <p className="mb-2 text-sm font-semibold text-[#0A192F]">{example.title}</p>
                <div className="mb-2 rounded bg-[#F7F8F9] p-2 font-mono text-xs text-[#0A192F]">{example.message}</div>
                <p className="text-xs text-[#4B5563]">{example.description}</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card className="border-[#FF5A00]" data-testid="whatsapp-test-panel-card">
        <CardHeader className="border-b border-[#E2E8F0] bg-[#FF5A00]/5">
          <CardTitle className="flex items-center gap-2 text-lg">
            <PlayCircle size={20} weight="duotone" />
            Test Message Parser
          </CardTitle>
          <CardDescription>Preview the expected structure before a supervisor sends it live.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4 p-6">
          <div>
            <Label htmlFor="test-message">Enter Test Message</Label>
            <div className="mt-2 flex gap-2">
              <Input id="test-message" value={testMessage} onChange={(event) => setTestMessage(event.target.value)} placeholder="ATT EMP001 Present SITE1" className="font-mono" data-testid="whatsapp-test-message-input" />
              <Button onClick={parseTestMessage} className="flex-shrink-0 bg-[#FF5A00] text-white hover:bg-[#E65100]" data-testid="whatsapp-parse-message-button">
                <PlayCircle size={18} weight="fill" className="mr-2" />
                Parse
              </Button>
            </div>
          </div>

          {parsedResult && (
            <div className={`rounded-lg border p-4 ${parsedResult.valid ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'}`} data-testid="whatsapp-parse-result">
              <div className="flex items-start gap-2">
                {parsedResult.valid ? (
                  <CheckCircle size={24} weight="fill" className="flex-shrink-0 text-green-600" />
                ) : (
                  <XCircle size={24} weight="fill" className="flex-shrink-0 text-red-600" />
                )}
                <div className="flex-1">
                  <p className="mb-2 text-sm font-semibold">{parsedResult.valid ? '✅ Valid Message' : '❌ Invalid Message'}</p>
                  {parsedResult.valid ? (
                    <div className="space-y-1 text-sm">
                      <p><span className="font-semibold">Type:</span> {parsedResult.type}</p>
                      <p><span className="font-semibold">Employee ID:</span> {parsedResult.empId}</p>
                      {parsedResult.status && <p><span className="font-semibold">Status:</span> {parsedResult.status}</p>}
                      {parsedResult.hours && <p><span className="font-semibold">Hours:</span> {parsedResult.hours}</p>}
                      {parsedResult.amount && <p><span className="font-semibold">Amount:</span> ₹{parsedResult.amount}</p>}
                      <p><span className="font-semibold">Site:</span> {parsedResult.site}</p>
                    </div>
                  ) : (
                    <p className="text-sm text-red-700">{parsedResult.error}</p>
                  )}
                </div>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      <Card className="border-[#E2E8F0]" data-testid="whatsapp-command-reference-card">
        <CardHeader className="border-b border-[#E2E8F0]">
          <CardTitle className="text-lg">Command Reference</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4 p-6">
          <div>
            <h3 className="mb-2 font-semibold text-[#0A192F]">Attendance Command</h3>
            <code className="block rounded bg-[#F7F8F9] px-3 py-2 font-mono text-sm">ATT &lt;EmpID&gt; &lt;Status&gt; &lt;SiteCode&gt; [Date]</code>
            <p className="mt-1 text-sm text-[#4B5563]">Status: Present, HalfDay, Leave, Absent, WO, Holiday</p>
          </div>

          <div>
            <h3 className="mb-2 font-semibold text-[#0A192F]">Overtime Command</h3>
            <code className="block rounded bg-[#F7F8F9] px-3 py-2 font-mono text-sm">OT &lt;EmpID&gt; &lt;Hours&gt; &lt;SiteCode&gt; [Date]</code>
            <p className="mt-1 text-sm text-[#4B5563]">Hours can be decimal (for example: 4.5).</p>
          </div>

          <div>
            <h3 className="mb-2 font-semibold text-[#0A192F]">Advance Command</h3>
            <code className="block rounded bg-[#F7F8F9] px-3 py-2 font-mono text-sm">ADV &lt;EmpID&gt; &lt;Amount&gt; &lt;SiteCode&gt; [Date]</code>
            <p className="mt-1 text-sm text-[#4B5563]">Amount should be in rupees (for example: 500 or 1000).</p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
