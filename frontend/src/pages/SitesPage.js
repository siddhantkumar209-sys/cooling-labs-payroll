import React, { useState, useEffect } from 'react';
import api from '../utils/api';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '../components/ui/dialog';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '../components/ui/table';
import { toast } from 'sonner';
import { Plus, MapPin } from '@phosphor-icons/react';

export default function SitesPage() {
  const [sites, setSites] = useState([]);
  const [loading, setLoading] = useState(true);
  const [dialogOpen, setDialogOpen] = useState(false);

  const [formData, setFormData] = useState({
    name: '',
    location: '',
    code: '',
  });

  useEffect(() => {
    fetchSites();
  }, []);

  const fetchSites = async () => {
    try {
      const response = await api.get('/sites');
      setSites(response.data);
    } catch (error) {
      toast.error('Failed to fetch sites');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await api.post('/sites', formData);
      toast.success('Site created successfully');
      setDialogOpen(false);
      resetForm();
      fetchSites();
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Failed to create site');
    }
  };

  const resetForm = () => {
    setFormData({ name: '', location: '', code: '' });
  };

  if (loading) {
    return <div className="text-center py-12" data-testid="sites-loading">Loading sites...</div>;
  }

  return (
    <div className="space-y-6" data-testid="sites-page">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }}>
            Site Management
          </h1>
          <p className="text-[#4B5563] mt-1">Manage construction sites</p>
        </div>
        <Dialog open={dialogOpen} onOpenChange={(open) => { setDialogOpen(open); if (!open) resetForm(); }}>
          <DialogTrigger asChild>
            <Button className="bg-[#FF5A00] hover:bg-[#E65100] text-white" data-testid="add-site-button">
              <Plus size={20} weight="bold" className="mr-2" />
              Add Site
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Add New Site</DialogTitle>
            </DialogHeader>
            <form onSubmit={handleSubmit} className="space-y-4" data-testid="site-form">
              <div className="space-y-2">
                <Label htmlFor="name">Site Name *</Label>
                <Input
                  id="name"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                  data-testid="site-name-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="location">Location</Label>
                <Input
                  id="location"
                  value={formData.location}
                  onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                  data-testid="site-location-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="code">Site Code</Label>
                <Input
                  id="code"
                  value={formData.code}
                  onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                  data-testid="site-code-input"
                />
              </div>
              <div className="flex justify-end gap-2 pt-4">
                <Button type="button" variant="outline" onClick={() => { setDialogOpen(false); resetForm(); }}>
                  Cancel
                </Button>
                <Button type="submit" className="bg-[#0A192F] hover:bg-[#112240]" data-testid="save-site-button">
                  Create Site
                </Button>
              </div>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Sites Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4" data-testid="sites-grid">
        {sites.length === 0 ? (
          <div className="col-span-full text-center py-12 text-[#4B5563]">
            No sites found. Add your first site to get started.
          </div>
        ) : (
          sites.map((site) => (
            <div
              key={site.id}
              className="bg-white p-6 rounded-md border border-[#E2E8F0] shadow-sm hover:shadow-md transition-shadow"
              data-testid={`site-card-${site.id}`}
            >
              <div className="flex items-start gap-3">
                <div className="bg-[#FF5A00]/10 p-3 rounded-md">
                  <MapPin size={24} weight="duotone" className="text-[#FF5A00]" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-lg text-[#0A192F]">{site.name}</h3>
                  {site.location && (
                    <p className="text-sm text-[#4B5563] mt-1">{site.location}</p>
                  )}
                  {site.code && (
                    <p className="text-xs text-[#4B5563] mt-2">Code: {site.code}</p>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
