import React, { useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import api from '../utils/api';
import { formatCurrency, formatDate } from '../utils/helpers';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { toast } from 'sonner';
import {
  CalendarBlank,
  Check,
  Crown,
  Building,
  Lightning,
  Rocket,
  ShieldCheck,
  Users,
} from '@phosphor-icons/react';

const plans = [
  {
    id: 'free',
    apiValue: 'Free',
    name: 'FREE',
    price: 0,
    interval: 'Forever',
    maxEmployees: 5,
    features: [
      'Up to 5 employees',
      'Basic attendance tracking',
      'Monthly payroll generation',
      'Email support',
      '7-day trial',
    ],
    icon: Building,
    iconBg: 'bg-slate-100',
    iconColor: 'text-slate-700',
    buttonClass: 'bg-[#0A192F] text-white hover:bg-[#112240]',
  },
  {
    id: 'basic',
    apiValue: 'Basic',
    name: 'BASIC',
    price: 999,
    interval: 'month',
    maxEmployees: 50,
    features: [
      'Up to 50 employees',
      'Advanced attendance',
      'Unlimited payroll',
      'WhatsApp integration',
      'Priority email support',
      'Excel exports',
    ],
    icon: Rocket,
    iconBg: 'bg-[#FFF1E8]',
    iconColor: 'text-[#FF5A00]',
    buttonClass: 'bg-[#FF5A00] text-white hover:bg-[#E65100]',
    popular: true,
  },
  {
    id: 'professional',
    apiValue: 'Professional',
    name: 'PROFESSIONAL',
    price: 2999,
    interval: 'month',
    maxEmployees: 200,
    features: [
      'Up to 200 employees',
      'Everything in BASIC',
      'Multi-site management',
      'Custom reports',
      'API access',
      'Phone support',
    ],
    icon: Lightning,
    iconBg: 'bg-[#EBF4FF]',
    iconColor: 'text-[#1D4ED8]',
    buttonClass: 'bg-[#0A192F] text-white hover:bg-[#112240]',
  },
  {
    id: 'enterprise',
    apiValue: 'Enterprise',
    name: 'ENTERPRISE',
    price: 9999,
    interval: 'month',
    maxEmployees: 999,
    features: [
      'Up to 999 employees',
      'Everything in PROFESSIONAL',
      'Dedicated account manager',
      'Custom integrations',
      '24/7 priority support',
      'SLA guarantee',
    ],
    icon: Crown,
    iconBg: 'bg-[#FEF3C7]',
    iconColor: 'text-[#B45309]',
    buttonClass: 'bg-[#0A192F] text-white hover:bg-[#112240]',
  },
];

export default function BillingPage() {
  const { user } = useAuth();
  const [subscription, setSubscription] = useState(null);
  const [loading, setLoading] = useState(true);
  const [upgradingTo, setUpgradingTo] = useState(null);

  useEffect(() => {
    const fetchSubscription = async () => {
      try {
        const response = await api.get('/subscription/status');
        setSubscription(response.data);
      } catch (error) {
        toast.error('Failed to fetch subscription details');
      } finally {
        setLoading(false);
      }
    };

    fetchSubscription();
  }, []);

  useEffect(() => {
    if (window.Razorpay) {
      return undefined;
    }

    const script = document.createElement('script');
    script.src = 'https://checkout.razorpay.com/v1/checkout.js';
    script.async = true;
    script.setAttribute('data-testid', 'razorpay-checkout-script');
    document.body.appendChild(script);

    return () => {
      if (document.body.contains(script)) {
        document.body.removeChild(script);
      }
    };
  }, []);

  const refreshSubscription = async () => {
    const response = await api.get('/subscription/status');
    setSubscription(response.data);
  };

  const handleUpgrade = async (plan) => {
    if (plan.apiValue === 'Free') {
      toast.info('You are already on the free trial plan.');
      return;
    }

    setUpgradingTo(plan.apiValue);

    try {
      const orderResponse = await api.post('/subscription/create-order', {
        plan: plan.apiValue,
        payment_type: 'subscription',
      });

      if (!window.Razorpay) {
        throw new Error('Razorpay checkout is still loading. Please try again.');
      }

      const order = orderResponse.data;
      const razorpay = new window.Razorpay({
        key: order.key_id,
        amount: order.amount,
        currency: order.currency,
        order_id: order.order_id,
        name: 'Payroll System',
        description: `${plan.name} subscription`,
        prefill: {
          name: user?.full_name,
          email: user?.email,
        },
        theme: {
          color: '#FF5A00',
        },
        modal: {
          ondismiss: () => setUpgradingTo(null),
        },
        handler: async (response) => {
          try {
            await api.post('/subscription/verify-payment', {
              razorpay_order_id: response.razorpay_order_id,
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_signature: response.razorpay_signature,
              company_id: user.company_id,
            });

            toast.success(`Successfully upgraded to ${plan.name}.`);
            await refreshSubscription();
          } catch (error) {
            toast.error(error.response?.data?.detail || 'Payment verification failed');
          } finally {
            setUpgradingTo(null);
          }
        },
      });

      razorpay.open();
    } catch (error) {
      toast.error(error.response?.data?.detail || error.message || 'Failed to start Razorpay checkout');
      setUpgradingTo(null);
    }
  };

  if (loading) {
    return <div className="py-12 text-center" data-testid="billing-loading">Loading...</div>;
  }

  const currentPlan = String(subscription?.plan || '');
  const daysLeft = subscription?.trial_end_date
    ? Math.max(0, Math.ceil((new Date(subscription.trial_end_date) - new Date()) / (1000 * 60 * 60 * 24)))
    : 0;

  return (
    <div className="space-y-6" data-testid="billing-page">
      <div>
        <h1 className="text-3xl font-bold text-[#0A192F]" style={{ fontFamily: 'Chivo, sans-serif' }} data-testid="billing-heading">
          Billing & Subscription
        </h1>
        <p className="mt-1 text-[#4B5563]">Manage your plan, trial window, and renewal details.</p>
      </div>

      <Card className="border-[#FF5A00] bg-gradient-to-r from-[#FF5A00]/5 to-[#FF8A00]/5" data-testid="billing-current-plan-card">
        <CardContent className="p-6">
          <div className="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
            <div>
              <p className="text-sm font-medium text-[#4B5563]">Current Plan</p>
              <p className="mt-1 text-3xl font-bold text-[#0A192F]" data-testid="billing-current-plan-name">{currentPlan}</p>
              <div className="mt-3 flex flex-wrap items-center gap-4">
                <Badge className="bg-[#2E7D32] text-white" data-testid="billing-subscription-status">
                  {subscription?.subscription_status}
                </Badge>
                {subscription?.subscription_status === 'trial' && (
                  <span className="text-sm text-[#4B5563]" data-testid="billing-trial-days-left">
                    {daysLeft} days left in trial
                  </span>
                )}
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3 lg:min-w-[380px]">
              <div className="rounded-xl border border-[#E2E8F0] bg-white/80 p-4" data-testid="billing-employee-limit-card">
                <div className="flex items-center gap-3">
                  <Users size={18} weight="duotone" className="text-[#0A192F]" />
                  <div>
                    <p className="text-xs uppercase tracking-[0.18em] text-[#4B5563]">Employee limit</p>
                    <p className="text-lg font-semibold text-[#0A192F]">
                      {subscription?.max_employees >= 9999 ? 'Unlimited' : subscription?.max_employees}
                    </p>
                  </div>
                </div>
              </div>

              <div className="rounded-xl border border-[#E2E8F0] bg-white/80 p-4" data-testid="billing-trial-expiry-card">
                <div className="flex items-center gap-3">
                  <CalendarBlank size={18} weight="duotone" className="text-[#0A192F]" />
                  <div>
                    <p className="text-xs uppercase tracking-[0.18em] text-[#4B5563]">Trial expiry</p>
                    <p className="text-lg font-semibold text-[#0A192F]">{formatDate(subscription?.trial_end_date)}</p>
                  </div>
                </div>
              </div>

              <div className="rounded-xl border border-[#E2E8F0] bg-white/80 p-4" data-testid="billing-renewal-card">
                <div className="flex items-center gap-3">
                  <ShieldCheck size={18} weight="duotone" className="text-[#0A192F]" />
                  <div>
                    <p className="text-xs uppercase tracking-[0.18em] text-[#4B5563]">Renewal date</p>
                    <p className="text-lg font-semibold text-[#0A192F]">
                      {formatDate(subscription?.next_billing_date || subscription?.current_period_end)}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="mt-6 grid grid-cols-1 gap-4 border-t border-[#E2E8F0] pt-6 md:grid-cols-3" data-testid="billing-status-details-grid">
            <div>
              <p className="text-sm text-[#4B5563]">Company</p>
              <p className="font-semibold text-[#0A192F]" data-testid="billing-company-name">{subscription?.company_name}</p>
            </div>
            <div>
              <p className="text-sm text-[#4B5563]">Last payment</p>
              <p className="font-semibold text-[#0A192F]" data-testid="billing-last-payment">
                {subscription?.last_payment_amount ? formatCurrency(subscription.last_payment_amount) : 'No payment yet'}
              </p>
            </div>
            <div>
              <p className="text-sm text-[#4B5563]">Subscription note</p>
              <p className="font-semibold text-[#0A192F]" data-testid="billing-subscription-note">
                {subscription?.message || 'Your company account is available for use.'}
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      <div>
        <h2 className="mb-4 text-2xl font-bold text-[#0A192F]">Choose Your Plan</h2>
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
          {plans.map((plan) => {
            const Icon = plan.icon;
            const isCurrentPlan = currentPlan.toLowerCase() === plan.apiValue.toLowerCase();

            return (
              <Card
                key={plan.id}
                className={`relative ${plan.popular ? 'border-2 border-[#FF5A00]' : 'border-[#E2E8F0]'} ${isCurrentPlan ? 'bg-[#F7F8F9]' : ''}`}
                data-testid={`billing-plan-card-${plan.id}`}
              >
                {plan.popular && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2 transform">
                    <Badge className="bg-[#FF5A00] text-white" data-testid={`billing-popular-badge-${plan.id}`}>Most Popular</Badge>
                  </div>
                )}

                <CardHeader className="pb-4 text-center">
                  <div className={`mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full ${plan.iconBg}`}>
                    <Icon size={32} weight="duotone" className={plan.iconColor} />
                  </div>
                  <CardTitle className="text-2xl" data-testid={`billing-plan-name-${plan.id}`}>{plan.name}</CardTitle>
                  <div className="mt-4">
                    {plan.price === 0 ? (
                      <div className="text-3xl font-bold text-[#0A192F]">Free</div>
                    ) : (
                      <div>
                        <span className="text-4xl font-bold text-[#0A192F]">₹{plan.price}</span>
                        <span className="text-[#4B5563]">/{plan.interval}</span>
                      </div>
                    )}
                  </div>
                  <p className="mt-2 text-sm text-[#4B5563]">Up to {plan.maxEmployees} employees</p>
                </CardHeader>

                <CardContent className="space-y-4">
                  <ul className="space-y-2">
                    {plan.features.map((feature) => (
                      <li key={feature} className="flex items-start gap-2 text-sm">
                        <Check size={18} weight="bold" className="mt-0.5 flex-shrink-0 text-[#2E7D32]" />
                        <span className="text-[#4B5563]">{feature}</span>
                      </li>
                    ))}
                  </ul>

                  <Button
                    className={`w-full ${isCurrentPlan ? 'cursor-not-allowed bg-gray-300' : plan.buttonClass}`}
                    disabled={isCurrentPlan || upgradingTo === plan.apiValue}
                    onClick={() => handleUpgrade(plan)}
                    data-testid={`upgrade-${plan.id}-button`}
                  >
                    {isCurrentPlan ? 'Current Plan' : upgradingTo === plan.apiValue ? 'Processing...' : 'Upgrade'}
                  </Button>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </div>
    </div>
  );
}